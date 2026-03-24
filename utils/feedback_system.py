"""
反馈系统
提供简洁明了的训练反馈
"""

class FeedbackSystem:
    """反馈系统类"""
    
    def __init__(self):
        # 反馈模板
        self.feedback_templates = {
            'schulte_table': {
                'success': "🎉 完成！用时: {time:.1f}秒 | 历史最佳: {best_time:.1f}秒",
                'error': "❌ 顺序错误！应该点击数字 {expected}，而不是 {actual}",
                'progress': "📊 进度: {completed}/{total} | 用时: {time:.1f}秒 | 速度: {speed:.1f}个/秒"
            },
            'stop_task': {
                'success': "🎯 完成！抑制成功率: {success_rate:.1%} | 平均反应时间: {reaction_time:.0f}ms",
                'error': "⚠️ 停止信号出现时请及时抑制反应",
                'progress': "🛑 已完成: {completed}/{total}次试验 | 成功率: {success_rate:.1%}"
            },
            'working_memory': {
                'success': "🧠 完成！准确率: {accuracy:.1%} | 序列长度: {length}",
                'error': "❌ 记忆错误！正确序列: {correct_sequence}",
                'progress': "💭 难度: {length}个元素 | 准确率: {accuracy:.1%}"
            }
        }
        
        # 鼓励性话语
        self.encouragements = [
            "💪 坚持就是胜利！",
            "🚀 每天进步一点点！", 
            "🌟 你的大脑正在变得更强大！",
            "🎯 专注是成功的关键！",
            "🔥 每一次训练都在塑造更好的你！"
        ]
    
    def get_feedback(self, module, performance_data, feedback_type='success'):
        """
        获取反馈信息
        
        Args:
            module: 训练模块
            performance_data: 表现数据字典
            feedback_type: 反馈类型 ('success', 'error', 'progress')
            
        Returns:
            str: 格式化后的反馈信息
        """
        template = self.feedback_templates[module][feedback_type]
        
        try:
            feedback = template.format(**performance_data)
            
            # 如果是成功反馈，添加随机鼓励话语
            if feedback_type == 'success':
                import random
                encouragement = random.choice(self.encouragements)
                feedback += f"\n{encouragement}"
            
            return feedback
        except KeyError as e:
            return f"反馈生成错误: {e}"
    
    def get_training_summary(self, module, session_data):
        """
        生成训练总结
        
        Args:
            module: 训练模块
            session_data: 会话数据
            
        Returns:
            dict: 训练总结信息
        """
        summary = {
            'module': module,
            'duration': session_data.get('duration', 0),
            'performance': session_data.get('performance', 0),
            'timestamp': session_data.get('timestamp'),
            'improvement': self._calculate_improvement(module, session_data)
        }
        
        # 添加模块特定的总结信息
        if module == 'schulte_table':
            summary.update({
                'table_size': session_data.get('size', 5),
                'speed_per_second': session_data.get('speed', 0)
            })
        elif module == 'stop_task':
            summary.update({
                'success_rate': session_data.get('success_rate', 0),
                'avg_reaction_time': session_data.get('reaction_time', 0)
            })
        elif module == 'working_memory':
            summary.update({
                'sequence_length': session_data.get('length', 3),
                'accuracy': session_data.get('accuracy', 0)
            })
        
        return summary
    
    def _calculate_improvement(self, module, session_data):
        """计算改进程度"""
        # 这里可以添加与历史数据的比较逻辑
        # 暂时返回简单改进提示
        return "与上次训练相比保持稳定"
    
    def get_visual_feedback(self, module, performance_data):
        """
        生成可视化反馈
        
        Args:
            module: 训练模块
            performance_data: 表现数据
            
        Returns:
            dict: 可视化反馈配置
        """
        visual_config = {
            'type': 'progress',
            'value': 0,
            'max_value': 100,
            'color': 'green'
        }
        
        if module == 'schulte_table':
            # 舒尔特表：基于完成时间给出反馈
            time = performance_data.get('time', 0)
            if time <= 20:
                visual_config.update({'value': 90, 'color': 'green', 'label': '优秀'})
            elif time <= 30:
                visual_config.update({'value': 70, 'color': 'blue', 'label': '良好'})
            elif time <= 40:
                visual_config.update({'value': 50, 'color': 'orange', 'label': '一般'})
            else:
                visual_config.update({'value': 30, 'color': 'red', 'label': '需加强'})
        
        elif module == 'stop_task':
            # STOP训练：基于抑制成功率
            success_rate = performance_data.get('success_rate', 0)
            visual_config.update({
                'value': success_rate * 100,
                'label': f'{success_rate:.1%}'
            })
        
        elif module == 'working_memory':
            # 工作记忆：基于准确率
            accuracy = performance_data.get('accuracy', 0)
            visual_config.update({
                'value': accuracy * 100,
                'label': f'{accuracy:.1%}'
            })
        
        return visual_config