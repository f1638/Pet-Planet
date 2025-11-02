import random
from PyQt5.QtCore import QTimer, QPropertyAnimation, QPoint, QEasingCurve
from PyQt5.QtWidgets import QApplication

class BehaviorManager:
    def __init__(self, pet_window):
        self.pet_window = pet_window
        self.is_paused = False
        
        # 行为定时器
        self.behavior_timer = QTimer()
        self.behavior_timer.timeout.connect(self.random_behavior)
        
        # 移动动画
        self.move_animation = None
        
    def start(self):
        """开始行为系统"""
        self.behavior_timer.start(15000)  # 每15秒触发一次随机行为
        
    def pause(self):
        """暂停行为"""
        self.is_paused = True
        self.behavior_timer.stop()
        if self.move_animation:
            self.move_animation.stop()
            
    def resume(self):
        """恢复行为"""
        self.is_paused = False
        self.behavior_timer.start(15000)
        
    def random_behavior(self):
        """随机行为"""
        if self.is_paused:
            return
            
        behaviors = ['walk', 'idle', 'sleep']
        behavior = random.choice(behaviors)
        
        if behavior == 'walk':
            self.walk_randomly()
        elif behavior == 'idle':
            self.pet_window.animation_manager.set_state('idle')
        elif behavior == 'sleep':
            self.pet_window.animation_manager.set_state('sleep')
            
    def walk_randomly(self):
        """随机行走"""
        screen = QApplication.desktop().screenGeometry()
        
        # 随机目标位置
        target_x = random.randint(0, screen.width() - self.pet_window.width())
        target_y = random.randint(0, screen.height() - self.pet_window.height())
        
        # 设置行走动画
        self.pet_window.animation_manager.set_state('walk')
        
        # 创建移动动画
        self.move_animation = QPropertyAnimation(self.pet_window, b"pos")
        self.move_animation.setDuration(3000)  # 3秒
        self.move_animation.setStartValue(self.pet_window.pos())
        self.move_animation.setEndValue(QPoint(target_x, target_y))
        self.move_animation.setEasingCurve(QEasingCurve.InOutQuad)
        
        # 动画结束后切换到待机状态
        self.move_animation.finished.connect(
            lambda: self.pet_window.animation_manager.set_state('idle')
        )
        
        self.move_animation.start()