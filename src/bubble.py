from PyQt5.QtWidgets import QLabel
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QRect
from PyQt5.QtGui import QPainter, QColor, QPen, QFont, QPainterPath
import random
import datetime
import urllib.request
import json

class SpeechBubble(QLabel):
    """气泡对话框"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # 样式设置
        self.padding = 15
        self.bubble_color = QColor(255, 255, 255, 230)
        self.border_color = QColor(0, 0, 0, 255)
        self.text_color = QColor(0, 0, 0, 255)
        
        # 字体设置
        font = QFont()
        font.setFamily("微软雅黑")
        font.setPointSize(10)
        self.setFont(font)
        
        # 对齐方式
        self.setAlignment(Qt.AlignCenter)
        
        # 自动消失定时器
        self.hide_timer = QTimer()
        self.hide_timer.timeout.connect(self.hide)
        
    def show_message(self, text, duration=3000):
        """显示消息"""
        self.setText(text)
        
        # 计算气泡大小
        font_metrics = self.fontMetrics()
        text_width = font_metrics.horizontalAdvance(text)
        text_height = font_metrics.height()
        
        # 设置气泡大小（加上内边距和小尾巴空间）
        bubble_width = text_width + self.padding * 2
        bubble_height = text_height + self.padding * 2 + 20  # 20是小尾巴的高度
        
        self.setFixedSize(bubble_width, bubble_height)
        
        # 显示气泡
        self.show()
        
        # 设置自动隐藏
        self.hide_timer.start(duration)
        
    def paintEvent(self, event):
        """绘制气泡"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 绘制圆角矩形气泡
        bubble_rect = QRect(0, 0, self.width(), self.height() - 20)
        
        # 填充背景
        painter.setBrush(self.bubble_color)
        painter.setPen(QPen(self.border_color, 2))
        painter.drawRoundedRect(bubble_rect, 10, 10)
        
        # 绘制小尾巴（三角形）
        path = QPainterPath()
        tail_x = self.width() // 4
        path.moveTo(tail_x, self.height() - 20)
        path.lineTo(tail_x - 10, self.height())
        path.lineTo(tail_x + 10, self.height() - 20)
        path.closeSubpath()
        
        painter.fillPath(path, self.bubble_color)
        painter.drawPath(path)
        
        # 绘制文字
        painter.setPen(self.text_color)
        text_rect = QRect(self.padding, self.padding, 
                         self.width() - self.padding * 2, 
                         self.height() - self.padding * 2 - 20)
        painter.drawText(text_rect, Qt.AlignCenter, self.text())


class BubbleManager:
    """气泡管理器"""
    def __init__(self, pet_window):
        self.pet_window = pet_window
        self.bubble = SpeechBubble()
        
        # 天气缓存（避免频繁请求）
        self.weather_cache = None
        self.weather_cache_time = None
        
        # 小新的经典台词
        self.messages = [
            "我是大象！",
            "动感光波！啊哈哈！",
            "我要吃巧克力饼干！",
            "美芽姐姐~",
            "屁屁！",
            "哈哈哈哈！",
            "好无聊啊...",
            "我要去玩了！",
            "今天天气真好！",
            "我是小新，5岁！",
            "小白，我们去散步吧！",
            "哈啰！",
            "我是动感超人！",
            "好困啊...",
            "我要睡觉了！",
            "再见！",
            "你好啊！",
            "我在工作呢！",
            "别打扰我！",
            "嘿嘿~"
        ]
        
        # 随机显示定时器
        self.random_timer = QTimer()
        self.random_timer.timeout.connect(self.show_random_message)
        
        # 位置更新定时器（让气泡跟随宠物移动）
        self.position_timer = QTimer()
        self.position_timer.timeout.connect(self.update_position)
        self.position_timer.start(50)  # 每50ms更新一次位置
        
    def start(self, interval=20000):
        """开始随机显示气泡"""
        self.random_timer.start(interval)  # 默认20秒显示一次
        
    def stop(self):
        """停止显示气泡"""
        self.random_timer.stop()
        self.position_timer.stop()
        self.bubble.hide()
        
    def show_random_message(self):
        """显示随机消息"""
        # 30%的几率显示动态信息，70%显示经典台词
        if random.random() < 0.3:
            message = self.get_dynamic_message()
        else:
            message = random.choice(self.messages)
        self.show_message(message)
    
    def get_dynamic_message(self):
        """获取动态信息（日期、时间等）"""
        now = datetime.datetime.now()
        
        # 日期信息
        date_messages = [
            f"今天是{now.month}月{now.day}日！",
            f"现在是{now.year}年啦！",
        ]
        
        # 时间信息
        hour = now.hour
        if 5 <= hour < 8:
            time_messages = [
                f"早上{hour}点了，该起床啦！",
                "早安～",
            ]
        elif 8 <= hour < 12:
            time_messages = [
                f"现在是上午{hour}点！",
                "上午好！",
                "要加油工作哦！",
            ]
        elif 12 <= hour < 14:
            time_messages = [
                "午餐时间！",
                "我要吃饭啦！",
                "中午好！",
            ]
        elif 14 <= hour < 18:
            time_messages = [
                f"下午{hour-12}点了！",
                "下午好！",
                "下午茶时间～",
            ]
        elif 18 <= hour < 22:
            time_messages = [
                f"晚上{hour-12}点了！",
                "晚上好！",
                "该吃晚饭啦！",
            ]
        else:
            time_messages = [
                f"已经晚上{hour if hour < 24 else hour-12}点了！",
                "该睡觉了！",
                "晚安～",
            ]
        
        # 星期信息
        weekdays = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
        weekday = weekdays[now.weekday()]
        week_messages = [
            f"今天是{weekday}！",
        ]
        
        if weekday == "星期五":
            week_messages.append("明天就周末啦！")
        elif weekday in ["星期六", "星期日"]:
            week_messages.append("周末快乐！")
        elif weekday == "星期一":
            week_messages.append("新的一周开始啦！")
        
        # 工作时长提醒
        work_messages = [
            f"你已经工作很久了，休息一下吧！",
            "记得多喝水哦！",
            "要注意保护眼睛！",
        ]
        
        # 天气信息
        weather_messages = self.get_weather_messages()
        
        # 随机选择一种类型的消息
        message_types = [date_messages, time_messages, week_messages, work_messages]
        if weather_messages:  # 如果有天气信息，也加入选择
            message_types.append(weather_messages)
        selected_type = random.choice(message_types)
        return random.choice(selected_type)
    
    def get_weather_messages(self):
        """获取天气信息"""
        print("\n=== 开始获取天气信息 ===")
        
        # 检查缓存（每30分钟更新一次）
        now = datetime.datetime.now()
        if self.weather_cache and self.weather_cache_time:
            time_diff = (now - self.weather_cache_time).total_seconds()
            if time_diff < 1800:  # 30分钟
                print(f"使用缓存的天气信息（{int(time_diff)}秒前获取）")
                print(f"缓存内容: {self.weather_cache}")
                return self.weather_cache
        
        try:
            # 使用OpenWeatherMap API（需要免费API Key）
            # 请在 https://openweathermap.org/api 注册获取API Key
            api_key = "6e59aa595abdc468e2f2caae68a0064b"  # kelly的API Key
            
            print(f"API Key: {api_key[:10]}..." if len(api_key) > 10 else f"API Key: {api_key}")
            
            # 暂时禁用，等待API Key激活（10-20分钟）
            print("⚠️  API Key正在激活中，请稍后再试")
            print("新注册的API Key通常需要10-20分钟才能使用")
            return [
                "今天天气不错！",
                "出门记得带伞！",
            ]
            
            # 如果没有API Key，返回默认消息
            if api_key == "YOUR_API_KEY_HERE":
                print("⚠️  未配置API Key，使用默认天气消息")
                print("请在 src/bubble.py 中配置API Key")
                return [
                    "今天天气不错！",
                    "出门记得带伞！",
                ]
            
            # 获取天气（这里以北京为例，可以改为你的城市）
            city = "Beijing"
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric&lang=zh_cn"
            
            print(f"请求城市: {city}")
            print(f"请求URL: {url[:80]}...")
            print("正在请求天气API...")
            
            with urllib.request.urlopen(url, timeout=5) as response:
                print(f"✅ API响应成功！状态码: {response.status}")
                data = json.loads(response.read().decode())
                print(f"原始数据: {json.dumps(data, ensure_ascii=False, indent=2)}")
                
                temp = int(data['main']['temp'])
                weather_desc = data['weather'][0]['description']
                feels_like = int(data['main']['feels_like'])
                humidity = data['main']['humidity']
                
                print(f"\n☀️  天气信息:")
                print(f"   气温: {temp}°C")
                print(f"   体感温度: {feels_like}°C")
                print(f"   天气: {weather_desc}")
                print(f"   湿度: {humidity}%")
                
                messages = [
                    f"今天气温{temp}°C！",
                    f"外面{weather_desc}！",
                    f"今天{temp}度，{weather_desc}！",
                ]
                
                # 根据气温给出建议
                if temp < 10:
                    messages.append("天气有点冷，多穿点！")
                elif temp > 30:
                    messages.append("天气好热，多喝水！")
                
                print(f"\n生成的消息: {messages}")
                
                # 缓存结果
                self.weather_cache = messages
                self.weather_cache_time = now
                print("✅ 天气信息已缓存")
                
                return messages
                
        except Exception as e:
            print(f"\n❌ 获取天气失败: {e}")
            print(f"错误类型: {type(e).__name__}")
            import traceback
            print(f"详细错误:\n{traceback.format_exc()}")
            
            # 失败时返回默认消息
            print("使用默认天气消息")
            return [
                "今天天气不错！",
                "出门记得带伞！",
            ]
        
    def show_message(self, text, duration=3000):
        """显示指定消息"""
        # 计算气泡位置（在宠物右上方）
        pet_pos = self.pet_window.pos()
        bubble_x = pet_pos.x() + 100  # 向右偏移100像素
        bubble_y = pet_pos.y() - 80  # 在宠物上方80像素
        
        self.bubble.move(bubble_x, bubble_y)
        self.bubble.show_message(text, duration)
        
    def update_position(self):
        """更新气泡位置（跟随宠物移动）"""
        if self.bubble.isVisible():
            pet_pos = self.pet_window.pos()
            bubble_x = pet_pos.x() + 100  # 向右偏移100像素
            bubble_y = pet_pos.y() - 80  # 在宠物上方80像素
            self.bubble.move(bubble_x, bubble_y)
    
    def add_message(self, message):
        """添加自定义消息"""
        if message not in self.messages:
            self.messages.append(message)