import random
import os
import urllib.request
from PyQt5.QtCore import QTimer
from PyQt5.QtGui import QPixmap, QPainter, QColor
from PIL import Image, ImageDraw

class AnimationManager:
    def __init__(self, label):
        self.label = label
        self.current_state = 'idle'
        self.current_frame = 0
        self.animations = {}
        
        # 动画定时器
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        
    def load_default_images(self):
        """加载图片（优先从文件加载，失败则使用代码生成）"""
        # 尝试从文件加载图片
        project_root = os.path.dirname(os.path.dirname(__file__))
        # 优先尝试从项目根目录的images文件夹加载
        assets_path = os.path.join(project_root, 'images')
        if not os.path.exists(assets_path):
            # 如果不存在，尝试assets/images
            assets_path = os.path.join(project_root, 'assets', 'images')
        
        if os.path.exists(assets_path):
            print(f"尝试从 {assets_path} 加载图片...")
            self.animations = {
                'idle': self.load_images_from_folder(os.path.join(assets_path, 'idle')),
                'walk': self.load_images_from_folder(os.path.join(assets_path, 'walk')),
                'sleep': self.load_images_from_folder(os.path.join(assets_path, 'sleep'))
            }
            
            # 检查是否成功加载，如果某个状态没有图片，使用代码生成
            if not self.animations['idle']:
                print("未找到idle图片，使用代码生成")
                self.animations['idle'] = self.create_idle_frames()
            if not self.animations['walk']:
                print("未找到walk图片，使用代码生成")
                self.animations['walk'] = self.create_walk_frames()
            if not self.animations['sleep']:
                print("未找到sleep图片，使用代码生成")
                self.animations['sleep'] = self.create_sleep_frames()
        else:
            print("assets目录不存在，使用代码生成图片")
            # 使用代码生成
            self.animations = {
                'idle': self.create_idle_frames(),
                'walk': self.create_walk_frames(),
                'sleep': self.create_sleep_frames()
            }
    
    def load_images_from_folder(self, folder_path):
        """从文件夹加载图片"""
        frames = []
        
        if not os.path.exists(folder_path):
            return frames
        
        # 获取所有PNG文件并排序
        image_files = sorted([f for f in os.listdir(folder_path) if f.endswith('.png')])
        
        for image_file in image_files:
            image_path = os.path.join(folder_path, image_file)
            try:
                pixmap = QPixmap(image_path)
                if not pixmap.isNull():
                    # 缩放到合适大小
                    pixmap = pixmap.scaled(150, 150, aspectRatioMode=1)  # 保持宽高比
                    frames.append(pixmap)
                    print(f"成功加载: {image_file}")
            except Exception as e:
                print(f"加载图片失败 {image_file}: {e}")
        
        return frames
    
    def download_image_from_url(self, url, save_path):
        """从URL下载图片"""
        try:
            print(f"正在下载: {url}")
            urllib.request.urlretrieve(url, save_path)
            print(f"下载成功: {save_path}")
            return True
        except Exception as e:
            print(f"下载失败 {url}: {e}")
            return False
    
    def setup_images_from_urls(self, image_urls):
        """
        从URL下载图片并保存到assets目录
        
        image_urls 示例:
        {
            'idle': ['http://example.com/idle1.png', 'http://example.com/idle2.png', ...],
            'walk': ['http://example.com/walk1.png', ...],
            'sleep': ['http://example.com/sleep1.png', ...]
        }
        """
        assets_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'images')
        
        for state, urls in image_urls.items():
            state_folder = os.path.join(assets_path, state)
            os.makedirs(state_folder, exist_ok=True)
            
            for idx, url in enumerate(urls, 1):
                filename = f"{state}_{idx}.png"
                save_path = os.path.join(state_folder, filename)
                
                # 如果文件已存在，跳过
                if os.path.exists(save_path):
                    print(f"文件已存在，跳过: {filename}")
                    continue
                
                self.download_image_from_url(url, save_path)
    
    def create_idle_frames(self):
        """创建待机动画帧"""
        frames = []
        for i in range(4):
            # 创建简单的蜡笔小新形象
            img = Image.new('RGBA', (150, 150), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # 头部（肤色，更大更圆）
            draw.ellipse([35, 20, 115, 95], fill=(255, 220, 177, 255))
            draw.ellipse([35, 20, 115, 95], outline=(0, 0, 0, 255), width=2)
            
            # 发型（左右两撮头发）
            draw.ellipse([30, 15, 50, 35], fill=(0, 0, 0, 255))
            draw.ellipse([100, 15, 120, 35], fill=(0, 0, 0, 255))
            
            # 粗眉毛（小新的标志性粗眉）
            draw.ellipse([45, 42, 68, 50], fill=(0, 0, 0, 255))
            draw.ellipse([82, 42, 105, 50], fill=(0, 0, 0, 255))
            
            # 眼睛（小圆点）
            eye_offset = i % 2  # 眨眼效果
            if eye_offset == 0:
                draw.ellipse([52, 55, 61, 64], fill=(0, 0, 0, 255))
                draw.ellipse([89, 55, 98, 64], fill=(0, 0, 0, 255))
            else:
                # 眨眼时画线
                draw.line([52, 60, 61, 60], fill=(0, 0, 0, 255), width=2)
                draw.line([89, 60, 98, 60], fill=(0, 0, 0, 255), width=2)
            
            # 鼻子
            draw.ellipse([72, 68, 78, 74], fill=(255, 200, 160, 255))
            
            # 嘴巴（大大的笑容）
            draw.arc([55, 70, 95, 90], 0, 180, fill=(0, 0, 0, 255), width=3)
            
            # 身体（红色上衣）
            draw.rectangle([45, 95, 105, 125], fill=(220, 20, 20, 255))
            draw.rectangle([45, 95, 105, 125], outline=(0, 0, 0, 255), width=2)
            
            # 手臂
            draw.ellipse([25, 95, 45, 115], fill=(220, 20, 20, 255))
            draw.ellipse([105, 95, 125, 115], fill=(220, 20, 20, 255))
            draw.ellipse([25, 95, 45, 115], outline=(0, 0, 0, 255), width=2)
            draw.ellipse([105, 95, 125, 115], outline=(0, 0, 0, 255), width=2)
            
            # 手（肤色）
            draw.ellipse([20, 108, 30, 118], fill=(255, 220, 177, 255))
            draw.ellipse([120, 108, 130, 118], fill=(255, 220, 177, 255))
            
            # 短裤（黄色）
            draw.rectangle([45, 125, 105, 135], fill=(255, 200, 0, 255))
            draw.rectangle([45, 125, 105, 135], outline=(0, 0, 0, 255), width=2)
            
            # 腿
            draw.rectangle([50, 135, 68, 145], fill=(255, 220, 177, 255))
            draw.rectangle([82, 135, 100, 145], fill=(255, 220, 177, 255))
            draw.rectangle([50, 135, 68, 145], outline=(0, 0, 0, 255), width=1)
            draw.rectangle([82, 135, 100, 145], outline=(0, 0, 0, 255), width=1)
            
            # 鞋子（红色）
            draw.ellipse([48, 143, 70, 150], fill=(200, 0, 0, 255))
            draw.ellipse([80, 143, 102, 150], fill=(200, 0, 0, 255))
            
            # 转换为QPixmap
            frames.append(self.pil_to_pixmap(img))
            
        return frames
    
    def create_walk_frames(self):
        """创建行走动画帧"""
        frames = []
        for i in range(4):
            img = Image.new('RGBA', (150, 150), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # 头部（肤色）
            draw.ellipse([35, 20, 115, 95], fill=(255, 220, 177, 255))
            draw.ellipse([35, 20, 115, 95], outline=(0, 0, 0, 255), width=2)
            
            # 发型
            draw.ellipse([30, 15, 50, 35], fill=(0, 0, 0, 255))
            draw.ellipse([100, 15, 120, 35], fill=(0, 0, 0, 255))
            
            # 粗眉毛
            draw.ellipse([45, 42, 68, 50], fill=(0, 0, 0, 255))
            draw.ellipse([82, 42, 105, 50], fill=(0, 0, 0, 255))
            
            # 眼睛（开心的样子）
            draw.ellipse([52, 55, 61, 64], fill=(0, 0, 0, 255))
            draw.ellipse([89, 55, 98, 64], fill=(0, 0, 0, 255))
            
            # 鼻子
            draw.ellipse([72, 68, 78, 74], fill=(255, 200, 160, 255))
            
            # 嘴巴（大笑）
            draw.arc([55, 70, 95, 90], 0, 180, fill=(0, 0, 0, 255), width=3)
            
            # 身体
            draw.rectangle([45, 95, 105, 125], fill=(220, 20, 20, 255))
            draw.rectangle([45, 95, 105, 125], outline=(0, 0, 0, 255), width=2)
            
            # 手臂摆动
            arm_offset = 5 if i % 2 == 0 else -5
            draw.ellipse([25, 95 + arm_offset, 45, 115 + arm_offset], fill=(220, 20, 20, 255))
            draw.ellipse([105, 95 - arm_offset, 125, 115 - arm_offset], fill=(220, 20, 20, 255))
            draw.ellipse([25, 95 + arm_offset, 45, 115 + arm_offset], outline=(0, 0, 0, 255), width=2)
            draw.ellipse([105, 95 - arm_offset, 125, 115 - arm_offset], outline=(0, 0, 0, 255), width=2)
            
            # 手
            draw.ellipse([20, 108 + arm_offset, 30, 118 + arm_offset], fill=(255, 220, 177, 255))
            draw.ellipse([120, 108 - arm_offset, 130, 118 - arm_offset], fill=(255, 220, 177, 255))
            
            # 短裤
            draw.rectangle([45, 125, 105, 135], fill=(255, 200, 0, 255))
            draw.rectangle([45, 125, 105, 135], outline=(0, 0, 0, 255), width=2)
            
            # 腿（行走动作）
            leg_offset = 8 if i % 2 == 0 else -8
            draw.rectangle([50 + leg_offset, 135, 68 + leg_offset, 145], fill=(255, 220, 177, 255))
            draw.rectangle([82 - leg_offset, 135, 100 - leg_offset, 145], fill=(255, 220, 177, 255))
            draw.rectangle([50 + leg_offset, 135, 68 + leg_offset, 145], outline=(0, 0, 0, 255), width=1)
            draw.rectangle([82 - leg_offset, 135, 100 - leg_offset, 145], outline=(0, 0, 0, 255), width=1)
            
            # 鞋子
            draw.ellipse([48 + leg_offset, 143, 70 + leg_offset, 150], fill=(200, 0, 0, 255))
            draw.ellipse([80 - leg_offset, 143, 102 - leg_offset, 150], fill=(200, 0, 0, 255))
            
            frames.append(self.pil_to_pixmap(img))
            
        return frames
    
    def create_sleep_frames(self):
        """创建睡觉动画帧"""
        frames = []
        for i in range(2):
            img = Image.new('RGBA', (150, 150), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # 头部（躺着）
            draw.ellipse([20, 70, 90, 120], fill=(255, 220, 177, 255))
            draw.ellipse([20, 70, 90, 120], outline=(0, 0, 0, 255), width=2)
            
            # 发型
            draw.ellipse([15, 65, 35, 85], fill=(0, 0, 0, 255))
            draw.ellipse([75, 65, 95, 85], fill=(0, 0, 0, 255))
            
            # 粗眉毛（睡觉时）
            draw.ellipse([30, 85, 48, 92], fill=(0, 0, 0, 255))
            draw.ellipse([62, 85, 80, 92], fill=(0, 0, 0, 255))
            
            # 闭眼
            draw.line([35, 95, 50, 95], fill=(0, 0, 0, 255), width=3)
            draw.line([60, 95, 75, 95], fill=(0, 0, 0, 255), width=3)
            
            # 鼻子
            draw.ellipse([52, 100, 58, 106], fill=(255, 200, 160, 255))
            
            # 嘴巴（微笑）
            draw.arc([40, 105, 70, 115], 0, 180, fill=(0, 0, 0, 255), width=2)
            
            # 身体（躺着）
            draw.ellipse([30, 120, 120, 145], fill=(220, 20, 20, 255))
            draw.ellipse([30, 120, 120, 145], outline=(0, 0, 0, 255), width=2)
            
            # 短裤
            draw.rectangle([90, 125, 130, 140], fill=(255, 200, 0, 255))
            draw.rectangle([90, 125, 130, 140], outline=(0, 0, 0, 255), width=2)
            
            # 腿
            draw.rectangle([120, 130, 135, 145], fill=(255, 220, 177, 255))
            draw.rectangle([120, 130, 135, 145], outline=(0, 0, 0, 255), width=1)
            
            # ZZZ (睡觉符号)
            if i == 0:
                draw.text([95, 55], "Z", fill=(100, 100, 100, 200))
                draw.text([105, 45], "Z", fill=(100, 100, 100, 150))
                draw.text([115, 35], "z", fill=(100, 100, 100, 100))
            
            frames.append(self.pil_to_pixmap(img))
            
        return frames
    
    def pil_to_pixmap(self, pil_image):
        """将PIL Image转换为QPixmap"""
        # 保存到字节流
        import io
        buffer = io.BytesIO()
        pil_image.save(buffer, format='PNG')
        buffer.seek(0)
        
        pixmap = QPixmap()
        pixmap.loadFromData(buffer.read())
        return pixmap
    
    def start(self):
        """开始动画"""
        self.timer.start(500)  # 500ms更新一次（动画帧切换速度）
        
    def stop(self):
        """停止动画"""
        self.timer.stop()
        
    def update_frame(self):
        """更新动画帧"""
        if self.current_state in self.animations:
            frames = self.animations[self.current_state]
            if frames:
                self.current_frame = (self.current_frame + 1) % len(frames)
                self.label.setPixmap(frames[self.current_frame])
                
    def set_state(self, state):
        """设置动画状态"""
        if state in self.animations:
            self.current_state = state
            self.current_frame = 0
            
    def next_state(self):
        """切换到下一个状态"""
        states = list(self.animations.keys())
        current_index = states.index(self.current_state)
        next_index = (current_index + 1) % len(states)
        self.set_state(states[next_index])