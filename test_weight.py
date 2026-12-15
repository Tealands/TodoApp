import unittest
from unittest.mock import MagicMock, patch

import app


class WeightTests(unittest.TestCase):
    def setUp(self):
        self.client = app.app.test_client()
        self.task = {
            'text': '課題', 'listType': 'main', 'done': False,
            'credits': 2, 'gradePercent': 30,
        }

    def test_create_and_update_weight(self):
        conn = MagicMock()
        cursor = conn.cursor.return_value
        cursor.fetchone.return_value = (42,)
        with patch.object(app, 'get_conn', return_value=conn):
            response = self.client.post('/api/tasks', json=self.task)
            self.assertEqual(response.status_code, 201)
            self.assertAlmostEqual(response.json['weight'], 0.6)
            self.assertEqual(cursor.execute.call_args_list[0].args[1][-3:], (2, 30, 0.6))

            response = self.client.put('/api/tasks/42', json={
                **self.task, 'credits': 1.5, 'gradePercent': 25,
            })
            self.assertEqual(response.status_code, 200)
            self.assertEqual(cursor.execute.call_args.args[1][-4:], (1.5, 25, 0.375, 42))

            response = self.client.put('/api/tasks/42', json={
                **self.task, 'credits': None, 'gradePercent': None,
            })
            self.assertEqual(response.status_code, 200)
            self.assertEqual(cursor.execute.call_args.args[1][-4:], (None, None, None, 42))

            old_client_task = {k: v for k, v in self.task.items() if k not in ('credits', 'gradePercent')}
            response = self.client.put('/api/tasks/42', json=old_client_task)
            self.assertEqual(response.status_code, 200)
            self.assertNotIn('TaskWeight', cursor.execute.call_args.args[0])

    def test_invalid_and_missing_inputs(self):
        for credits, percent in ((2, None), (-1, 30), (2, 101), (True, 30), (2, 'NaN')):
            with self.subTest(credits=credits, percent=percent):
                response = self.client.post('/api/tasks', json={
                    **self.task, 'credits': credits, 'gradePercent': percent,
                })
                self.assertEqual(response.status_code, 400)
                self.assertIn('error', response.json)

        self.assertEqual(app._weight_values({}), (None, None, None))
        self.assertEqual(app._weight_values({'credits': 0, 'gradePercent': 0}), (0, 0, 0))
        response = self.client.put('/api/tasks/42', json={'text': '課題', 'done': False, 'credits': 2})
        self.assertEqual(response.status_code, 400)

    def test_existing_table_adds_missing_columns(self):
        conn = MagicMock()
        cursor = conn.cursor.return_value
        cursor.tables.return_value = [type('Table', (), {'table_name': 'Tasks'})()]
        cursor.columns.return_value = [
            type('Column', (), {'column_name': name})()
            for name in ('Lesson', 'EstMinutes', 'Progress', 'Credits')
        ]
        with patch.object(app.pyodbc, 'connect', return_value=conn):
            app.ensure_table('test.accdb')
        statements = [call.args[0] for call in cursor.execute.call_args_list]
        self.assertEqual(statements, [
            'ALTER TABLE Tasks ADD COLUMN GradePercent DOUBLE',
            'ALTER TABLE Tasks ADD COLUMN TaskWeight DOUBLE',
        ])


if __name__ == '__main__':
    unittest.main()
