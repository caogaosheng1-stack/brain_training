"""
数据管理工具
负责用户数据、训练记录的存储和管理
"""

import json
import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import os

class DataManager:
    """数据管理类"""
    
    def __init__(self):
        self.db_path = 'brain_training.db'
        self.user_data_file = 'user_data.json'
        self.init_database()
    
    def init_database(self):
        """初始化SQLite数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建训练记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS training_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                module TEXT NOT NULL,
                performance REAL,
                duration REAL,
                difficulty TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建用户进度表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE UNIQUE,
                training_count INTEGER DEFAULT 0,
                total_duration INTEGER DEFAULT 0
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def load_user_data(self):
        """加载用户数据"""
        try:
            with open(self.user_data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return self.create_default_user_data()
    
    def create_default_user_data(self):
        """创建默认用户数据"""
        default_data = {
            'user_id': 'default_user',
            'created_at': datetime.now().isoformat(),
            'baseline_completed': False,
            'training_days': 0,
            'last_training_date': None,
            'best_schulte_time': float('inf'),
            'best_stop_success_rate': 0,
            'best_working_memory_score': 0,
            'recent_training': [],
            'personal_constraints': {
                'daily_max_minutes': 15,
                'module_max_rounds': 2,
                'fragmented_mode': True
            },
            'difficulty_settings': {
                'schulte_table': {'size': 5},
                'stop_task': {'stop_probability': 0.2},
                'working_memory': {'sequence_length': 3}
            }
        }
        
        # 保存默认数据
        self.save_user_data(default_data)
        return default_data
    
    def save_user_data(self, user_data):
        """保存用户数据"""
        with open(self.user_data_file, 'w', encoding='utf-8') as f:
            json.dump(user_data, f, ensure_ascii=False, indent=2)
    
    def save_training_record(self, record):
        """保存训练记录到数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO training_records 
            (module, performance, duration, difficulty, timestamp)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            record['module'],
            record.get('performance'),
            record.get('duration'),
            record.get('difficulty', 'normal'),
            record.get('timestamp', datetime.now().isoformat())
        ))
        
        # 更新用户进度
        today = datetime.now().date().isoformat()
        cursor.execute('''
            INSERT OR REPLACE INTO user_progress (date, training_count, total_duration)
            VALUES (?, 
                    COALESCE((SELECT training_count FROM user_progress WHERE date = ?), 0) + 1,
                    COALESCE((SELECT total_duration FROM user_progress WHERE date = ?), 0) + ?)
        ''', (today, today, today, record.get('duration', 0)))
        
        conn.commit()
        conn.close()
        
        # 更新用户数据文件中的最近训练记录
        user_data = self.load_user_data()
        user_data['recent_training'].append({
            'module': record['module'],
            'performance': record.get('performance'),
            'timestamp': record.get('timestamp')
        })
        
        # 只保留最近10条记录
        user_data['recent_training'] = user_data['recent_training'][-10:]
        
        # 更新连续训练天数
        self.update_training_streak(user_data)
        
        self.save_user_data(user_data)
    
    def update_training_streak(self, user_data):
        """更新连续训练天数"""
        today = datetime.now().date()
        last_training_date = user_data.get('last_training_date')
        
        if last_training_date:
            last_date = datetime.fromisoformat(last_training_date).date()
            days_diff = (today - last_date).days
            
            if days_diff == 1:
                # 连续训练
                user_data['training_days'] = user_data.get('training_days', 0) + 1
            elif days_diff > 1:
                # 中断训练，重置连续天数
                user_data['training_days'] = 1
            # 如果是同一天，不更新连续天数
        else:
            # 第一次训练
            user_data['training_days'] = 1
        
        user_data['last_training_date'] = today.isoformat()
    
    def get_training_history(self, module=None, days=30):
        """获取训练历史记录"""
        conn = sqlite3.connect(self.db_path)
        
        query = '''
            SELECT module, performance, duration, difficulty, timestamp
            FROM training_records
            WHERE timestamp >= datetime('now', ?)
        '''
        params = [f'-{days} days']
        
        if module:
            query += ' AND module = ?'
            params.append(module)
        
        query += ' ORDER BY timestamp DESC'
        
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        
        return df
    
    def get_training_stats(self, module=None, days=30):
        """获取训练统计信息"""
        df = self.get_training_history(module, days)
        
        if df.empty:
            return {}
        
        stats = {
            'total_sessions': len(df),
            'avg_performance': df['performance'].mean(),
            'best_performance': df['performance'].min(),
            'total_duration_minutes': df['duration'].sum() / 60,
            'recent_trend': self.calculate_recent_trend(df)
        }
        
        return stats
    
    def calculate_recent_trend(self, df):
        """计算近期趋势"""
        if len(df) < 2:
            return 'stable'
        
        # 取最近5次训练
        recent = df.head(5)
        
        if len(recent) < 2:
            return 'stable'
        
        # 计算性能变化趋势
        performances = recent['performance'].tolist()
        
        # 简单趋势判断
        if performances[0] < performances[-1]:
            return 'improving'
        elif performances[0] > performances[-1]:
            return 'declining'
        else:
            return 'stable'
    
    def export_to_csv(self):
        """导出数据到CSV文件"""
        # 导出训练记录
        df_records = self.get_training_history(days=365)  # 导出一年内的数据
        df_records.to_csv('training_records_export.csv', index=False, encoding='utf-8-sig')
        
        # 导出用户进度
        conn = sqlite3.connect(self.db_path)
        df_progress = pd.read_sql_query('SELECT * FROM user_progress', conn)
        df_progress.to_csv('user_progress_export.csv', index=False, encoding='utf-8-sig')
        conn.close()
        
        # 导出用户设置
        user_data = self.load_user_data()
        with open('user_settings_export.json', 'w', encoding='utf-8') as f:
            json.dump(user_data, f, ensure_ascii=False, indent=2)
    
    def load_last_session(self):
        """加载上次未完成的训练会话"""
        try:
            with open('last_session.json', 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return None
    
    def reset_data(self):
        """重置所有数据"""
        # 删除数据文件
        if os.path.exists(self.user_data_file):
            os.remove(self.user_data_file)
        
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        
        if os.path.exists('last_session.json'):
            os.remove('last_session.json')
        
        # 重新初始化
        self.init_database()
    
    def backup_data(self):
        """备份数据"""
        backup_time = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # 备份数据库
        if os.path.exists(self.db_path):
            backup_db = f'backup_{backup_time}.db'
            import shutil
            shutil.copy2(self.db_path, backup_db)
        
        # 备份用户数据
        if os.path.exists(self.user_data_file):
            backup_user = f'backup_{backup_time}_user.json'
            shutil.copy2(self.user_data_file, backup_user)
        
        return backup_time