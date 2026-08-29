import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from controller import Controller

def main():
    """Запускает охранную систему."""
    try:
        app = Controller()
        app.run()
    except KeyboardInterrupt:
        print("\nПрограмма остановлена пользователем.")
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()