"""PyInstaller 用エントリポイント（TodoApp.exe）

同じ実行ファイルが2つの役割を持つ:
  TodoApp.exe            → ランチャー（アニメ表示 → バックエンド起動 → ブラウザ表示）
  TodoApp.exe --backend  → Flask バックエンドサーバー本体

ランチャーは start_backend() で自分自身を --backend 付きで再起動するため、
1つの exe だけで完結する。
"""
import sys


def open_backend_console():
    """ウインドウ版のバックエンドにコンソールと標準出力を接続する。"""
    import ctypes

    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    if not kernel32.GetConsoleWindow() and not kernel32.AllocConsole():
        raise ctypes.WinError(ctypes.get_last_error())
    sys.stdout = open('CONOUT$', 'w', encoding='utf-8', errors='backslashreplace', buffering=1)
    sys.stderr = open('CONOUT$', 'w', encoding='utf-8', errors='backslashreplace', buffering=1)


if __name__ == "__main__":
    if "--backend" in sys.argv:
        open_backend_console()
        import app
        app.run_server()
    else:
        import launcher
        launcher.main()
