import sys
from PyQt5.QtWidgets import QApplication
from src.pet_window import PetWindow

def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    
    pet = PetWindow()
    pet.show()
    
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()