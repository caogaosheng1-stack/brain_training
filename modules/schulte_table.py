"""
舒尔特表训练模块
基于哈佛认知中心认证的视觉搜索与注意力训练
"""

import random
from datetime import datetime

class SchulteTable:
    """舒尔特表训练类"""
    
    def __init__(self, size=5):
        """
        初始化舒尔特表
        
        Args:
            size: 表格大小，默认为5x5
        """
        self.size = size
        self.total_numbers = size * size
        self.numbers = self.generate_table()
        self.start_time = None
        self.completion_time = None
        
    def generate_table(self):
        """
        生成随机数字表格
        
        Returns:
            list: 随机排列的数字列表
        """
        numbers = list(range(1, self.total_numbers + 1))
        random.shuffle(numbers)
        return numbers
    
    def start_timer(self):
        """开始计时"""
        self.start_time = datetime.now()
        
    def stop_timer(self):
        """停止计时并计算完成时间"""
        if self.start_time:
            self.completion_time = (datetime.now() - self.start_time).total_seconds()
            return self.completion_time
        return None
    
    def check_sequence(self, clicked_numbers):
        """
        验证点击顺序正确性
        
        Args:
            clicked_numbers: 用户点击的数字列表
            
        Returns:
            tuple: (是否正确, 错误信息)
        """
        if not clicked_numbers:
            return False, "请开始点击数字"
            
        # 检查是否按顺序点击
        expected_sequence = list(range(1, len(clicked_numbers) + 1))
        
        if clicked_numbers == expected_sequence:
            # 检查是否完成所有数字
            if len(clicked_numbers) == self.total_numbers:
                return True, "恭喜！训练完成"
            else:
                return True, f"正确！下一个数字是 {len(clicked_numbers) + 1}"
        else:
            # 找出第一个错误的位置
            for i, (clicked, expected) in enumerate(zip(clicked_numbers, expected_sequence)):
                if clicked != expected:
                    return False, f"顺序错误！应该点击数字 {expected}，而不是 {clicked}"
            
            return False, "未知错误"
    
    def get_current_progress(self, clicked_numbers):
        """
        获取当前训练进度
        
        Args:
            clicked_numbers: 已点击的数字列表
            
        Returns:
            dict: 进度信息
        """
        progress = len(clicked_numbers) / self.total_numbers * 100
        
        if self.start_time:
            current_time = (datetime.now() - self.start_time).total_seconds()
            speed = len(clicked_numbers) / current_time if current_time > 0 else 0
        else:
            current_time = 0
            speed = 0
            
        return {
            'progress_percent': progress,
            'completed_count': len(clicked_numbers),
            'total_count': self.total_numbers,
            'current_time': current_time,
            'speed_per_second': speed
        }
    
    def reset_table(self):
        """重置表格"""
        self.numbers = self.generate_table()
        self.start_time = None
        self.completion_time = None
    
    def get_difficulty_level(self):
        """获取当前难度级别"""
        if self.size <= 4:
            return "初级"
        elif self.size <= 6:
            return "中级"
        else:
            return "高级"
    
    def adjust_difficulty(self, performance_history):
        """
        根据历史表现调整难度
        
        Args:
            performance_history: 历史表现记录
            
        Returns:
            int: 建议的新表格大小
        """
        if not performance_history:
            return self.size
            
        # 计算平均完成时间
        avg_time = sum(performance_history) / len(performance_history)
        
        # 根据平均时间调整难度
        if avg_time < 15:  # 如果平均时间小于15秒，增加难度
            return min(self.size + 1, 8)  # 最大8x8
        elif avg_time > 40:  # 如果平均时间大于40秒，降低难度
            return max(self.size - 1, 3)  # 最小3x3
        else:
            return self.size  # 保持当前难度