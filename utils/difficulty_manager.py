"""
难度管理工具
基于三级阈值机制实现难度自适应调整
"""

class DifficultyManager:
    """难度管理类"""
    
    def __init__(self):
        # 每个模块的三级阈值配置
        self.thresholds = {
            'schulte_table': {
                'baseline': 25.0,  # 基准值(秒) - 5x5表格
                'challenge': 20.0, # 挑战值
                'frustration': 35.0, # 挫败值
                'size_adjust_rules': {
                    'increase': {'condition': '连续2次达到挑战值', 'new_size': '+1'},
                    'decrease': {'condition': '连续2次低于挫败值', 'new_size': '-1'}
                }
            },
            'stop_task': {
                'baseline': 0.75,  # 抑制成功率基准
                'challenge': 0.80,  # 挑战值
                'frustration': 0.60, # 挫败值
                'probability_adjust_rules': {
                    'increase': {'condition': '成功率>80%', 'new_prob': 0.3},
                    'decrease': {'condition': '成功率<60%', 'new_prob': 0.15}
                }
            },
            'working_memory': {
                'baseline': 0.70,  # 准确率基准
                'challenge': 0.85,  # 挑战值
                'frustration': 0.55, # 挫败值
                'sequence_adjust_rules': {
                    'increase': {'condition': '连续2次达到挑战值', 'new_length': '+1'},
                    'decrease': {'condition': '连续2次低于挫败值', 'new_length': '-1'}
                }
            }
        }
    
    def adjust_difficulty(self, module, recent_performance, current_settings):
        """
        根据最近表现调整难度
        
        Args:
            module: 训练模块名称
            recent_performance: 最近表现记录列表
            current_settings: 当前难度设置
            
        Returns:
            dict: 调整后的难度设置和建议
        """
        if len(recent_performance) < 2:
            return {
                'action': 'maintain',
                'reason': '数据不足，需要更多训练记录',
                'new_settings': current_settings
            }
        
        # 获取最近2次表现
        last_two = recent_performance[-2:]
        
        # 检查是否达到挑战条件
        if self._meets_challenge_condition(module, last_two):
            return self._increase_difficulty(module, current_settings)
        
        # 检查是否达到挫败条件
        if self._meets_frustration_condition(module, last_two):
            return self._decrease_difficulty(module, current_settings)
        
        # 保持当前难度
        return {
            'action': 'maintain',
            'reason': '表现稳定，继续当前难度',
            'new_settings': current_settings
        }
    
    def _meets_challenge_condition(self, module, last_two_performance):
        """检查是否达到挑战条件"""
        threshold = self.thresholds[module]['challenge']
        
        # 对于舒尔特表，时间是越低越好
        if module == 'schulte_table':
            return all(p <= threshold for p in last_two_performance)
        # 对于其他模块，准确率/成功率是越高越好
        else:
            return all(p >= threshold for p in last_two_performance)
    
    def _meets_frustration_condition(self, module, last_two_performance):
        """检查是否达到挫败条件"""
        threshold = self.thresholds[module]['frustration']
        
        # 对于舒尔特表，时间是越高越差
        if module == 'schulte_table':
            return all(p >= threshold for p in last_two_performance)
        # 对于其他模块，准确率/成功率是越低越差
        else:
            return all(p <= threshold for p in last_two_performance)
    
    def _increase_difficulty(self, module, current_settings):
        """提升难度"""
        new_settings = current_settings.copy()
        
        if module == 'schulte_table':
            current_size = new_settings.get('size', 5)
            new_size = min(current_size + 1, 8)  # 最大8x8
            new_settings['size'] = new_size
            reason = f"表现优秀！表格大小从 {current_size}x{current_size} 提升到 {new_size}x{new_size}"
        
        elif module == 'stop_task':
            current_prob = new_settings.get('stop_probability', 0.2)
            new_prob = min(current_prob + 0.05, 0.4)  # 最大40%
            new_settings['stop_probability'] = new_prob
            reason = f"抑制能力优秀！停止信号概率从 {current_prob:.1%} 提升到 {new_prob:.1%}"
        
        elif module == 'working_memory':
            current_length = new_settings.get('sequence_length', 3)
            new_length = min(current_length + 1, 8)  # 最大8个元素
            new_settings['sequence_length'] = new_length
            reason = f"记忆能力优秀！序列长度从 {current_length} 提升到 {new_length}"
        
        return {
            'action': 'increase',
            'reason': reason,
            'new_settings': new_settings
        }
    
    def _decrease_difficulty(self, module, current_settings):
        """降低难度"""
        new_settings = current_settings.copy()
        
        if module == 'schulte_table':
            current_size = new_settings.get('size', 5)
            new_size = max(current_size - 1, 3)  # 最小3x3
            new_settings['size'] = new_size
            reason = f"当前难度较高，表格大小从 {current_size}x{current_size} 降低到 {new_size}x{new_size}"
        
        elif module == 'stop_task':
            current_prob = new_settings.get('stop_probability', 0.2)
            new_prob = max(current_prob - 0.05, 0.1)  # 最小10%
            new_settings['stop_probability'] = new_prob
            reason = f"当前难度较高，停止信号概率从 {current_prob:.1%} 降低到 {new_prob:.1%}"
        
        elif module == 'working_memory':
            current_length = new_settings.get('sequence_length', 3)
            new_length = max(current_length - 1, 2)  # 最小2个元素
            new_settings['sequence_length'] = new_length
            reason = f"当前难度较高，序列长度从 {current_length} 降低到 {new_length}"
        
        return {
            'action': 'decrease',
            'reason': reason,
            'new_settings': new_settings
        }
    
    def get_recommended_duration(self, module, performance_history):
        """
        根据历史表现推荐训练时长
        
        Args:
            module: 训练模块
            performance_history: 历史表现记录
            
        Returns:
            int: 推荐时长（分钟）
        """
        if not performance_history:
            return 5  # 默认5分钟
        
        # 计算最近表现的平均水平
        recent_performance = performance_history[-5:]  # 最近5次
        avg_performance = sum(recent_performance) / len(recent_performance)
        
        baseline = self.thresholds[module]['baseline']
        
        # 根据表现水平调整时长
        if module == 'schulte_table':
            # 时间越短，表现越好，可以训练更久
            if avg_performance <= baseline * 0.8:  # 优秀
                return 8
            elif avg_performance >= baseline * 1.2:  # 需要加强
                return 3
            else:  # 正常
                return 5
        else:
            # 准确率/成功率越高，表现越好
            if avg_performance >= baseline * 1.1:  # 优秀
                return 8
            elif avg_performance <= baseline * 0.9:  # 需要加强
                return 3
            else:  # 正常
                return 5
    
    def get_personalized_feedback(self, module, current_performance, historical_trend):
        """
        生成个性化反馈
        
        Args:
            module: 训练模块
            current_performance: 当前表现
            historical_trend: 历史趋势 ('improving', 'declining', 'stable')
            
        Returns:
            str: 个性化反馈信息
        """
        baseline = self.thresholds[module]['baseline']
        challenge = self.thresholds[module]['challenge']
        
        if module == 'schulte_table':
            # 舒尔特表：时间越短越好
            if current_performance <= challenge:
                feedback = "🎯 优秀表现！已达到挑战水平"
            elif current_performance <= baseline:
                feedback = "👍 良好表现！保持在基准水平以上"
            else:
                feedback = "💪 继续努力！关注准确性和速度的平衡"
            
            # 添加趋势反馈
            if historical_trend == 'improving':
                feedback += " 📈 趋势向上，保持住！"
            elif historical_trend == 'declining':
                feedback += " 📉 注意最近表现有所下降"
        
        else:
            # 其他模块：准确率/成功率越高越好
            if current_performance >= challenge:
                feedback = "🎯 优秀表现！已达到挑战水平"
            elif current_performance >= baseline:
                feedback = "👍 良好表现！保持在基准水平以上"
            else:
                feedback = "💪 继续努力！关注准确性和专注度"
            
            # 添加趋势反馈
            if historical_trend == 'improving':
                feedback += " 📈 趋势向上，保持住！"
            elif historical_trend == 'declining':
                feedback += " 📉 注意最近表现有所下降"
        
        return feedback