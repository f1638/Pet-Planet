import sys
import random
from PyQt5.QtWidgets import QWidget, QLabel, QMenu, QAction, QSystemTrayIcon
from PyQt5.QtCore import Qt, QTimer, QPoint, QPropertyAnimation, QRect
from PyQt5.QtGui import QPixmap, QCursor, QIcon
from .animation import AnimationManager
from .behavior import BehaviorManager
from .bubble import BubbleManager

class PetWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.dragging = False
        self.offset = QPoint()
        
        self.init_ui()
        self.init_animation()
        self.init_behavior()
        self.init_tray()
        self.init_bubble()
        
    def init_ui(self):
        """初始化窗口"""
        # 设置窗口属性：无边框、透明背景、置顶
        self.setWindowFlags(
            Qt.FramelessWindowHint | 
            Qt.WindowStaysOnTopHint | 
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # 设置窗口大小
        self.resize(150, 150)
        
        # 创建显示标签
        self.label = QLabel(self)
        self.label.setScaledContents(True)
        self.label.resize(150, 150)
        
        # 设置初始位置（屏幕右下角）
        screen = QApplication.desktop().screenGeometry()
        self.move(screen.width() - 200, screen.height() - 250)
        
    def init_animation(self):
        """初始化动画管理器"""
        self.animation_manager = AnimationManager(self.label)
        self.animation_manager.load_default_images()
        self.animation_manager.start()
        
    def init_behavior(self):
        """初始化行为管理器"""
        self.behavior_manager = BehaviorManager(self)
        self.behavior_manager.start()
        
    def init_bubble(self):
        """初始化气泡对话框"""
        self.bubble_manager = BubbleManager(self)
        self.bubble_manager.start(20000)  # 每20秒显示一次
        
    def init_tray(self):
        """初始化系统托盘"""
        self.tray_icon = QSystemTrayIcon(self)
        
        # 创建托盘图标（使用默认图标）
        icon = self.style().standardIcon(self.style().SP_ComputerIcon)
        self.tray_icon.setIcon(icon)
        
        # 创建托盘菜单
        tray_menu = QMenu()
        
        show_action = QAction("显示", self)
        show_action.triggered.connect(self.show)
        tray_menu.addAction(show_action)
        
        hide_action = QAction("隐藏", self)
        hide_action.triggered.connect(self.hide)
        tray_menu.addAction(hide_action)
        
        tray_menu.addSeparator()
        
        quit_action = QAction("退出", self)
        quit_action.triggered.connect(self.quit_app)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()
        
        # 双击托盘图标显示/隐藏
        self.tray_icon.activated.connect(self.tray_icon_activated)
        
    def tray_icon_activated(self, reason):
        """托盘图标激活事件"""
        if reason == QSystemTrayIcon.DoubleClick:
            if self.isVisible():
                self.hide()
            else:
                self.show()
    
    def mousePressEvent(self, event):
        """鼠标按下事件"""
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.offset = event.pos()
            # 停止自动移动
            self.behavior_manager.pause()
        elif event.button() == Qt.RightButton:
            self.show_context_menu()
            
    def mouseMoveEvent(self, event):
        """鼠标移动事件"""
        if self.dragging:
            self.move(self.mapToGlobal(event.pos() - self.offset))
            
    def mouseReleaseEvent(self, event):
        """鼠标释放事件"""
        if event.button() == Qt.LeftButton:
            self.dragging = False
            # 恢复自动移动
            self.behavior_manager.resume()
            
    def mouseDoubleClickEvent(self, event):
        """鼠标双击事件"""
        if event.button() == Qt.LeftButton:
            # 切换动画状态
            self.animation_manager.next_state()
            # 显示气泡
            self.bubble_manager.show_random_message()
            
    def show_context_menu(self):
        """显示右键菜单"""
        menu = QMenu(self)
        
        # 动画状态切换
        idle_action = QAction("待机", self)
        idle_action.triggered.connect(lambda: self.animation_manager.set_state('idle'))
        menu.addAction(idle_action)
        
        walk_action = QAction("行走", self)
        walk_action.triggered.connect(lambda: self.animation_manager.set_state('walk'))
        menu.addAction(walk_action)
        
        sleep_action = QAction("睡觉", self)
        sleep_action.triggered.connect(lambda: self.animation_manager.set_state('sleep'))
        menu.addAction(sleep_action)
        
        menu.addSeparator()
        
        # 行为控制
        if self.behavior_manager.is_paused:
            resume_action = QAction("恢复移动", self)
            resume_action.triggered.connect(self.behavior_manager.resume)
            menu.addAction(resume_action)
        else:
            pause_action = QAction("暂停移动", self)
            pause_action.triggered.connect(self.behavior_manager.pause)
            menu.addAction(pause_action)
        
        menu.addSeparator()
        
        # 退出
        quit_action = QAction("退出", self)
        quit_action.triggered.connect(self.quit_app)
        menu.addAction(quit_action)
        
        menu.exec_(QCursor.pos())
        
    def quit_app(self):
        """退出应用"""
        self.tray_icon.hide()
        QApplication.quit()

from PyQt5.QtWidgets import QApplication