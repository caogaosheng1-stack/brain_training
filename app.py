"""
脑力训练网站 - 主程序入口
基于科学验证的认知训练模块，适配个人使用场景
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import json
import sqlite3
import os
from modules.schulte_table import SchulteTable
from utils.data_manager import DataManager
from utils.difficulty_manager import DifficultyManager
from utils.feedback_system import FeedbackSystem

# 页面配置
st.set_page_config(
    page_title="脑力训练中心",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化数据管理器
data_manager = DataManager()
feedback_system = FeedbackSystem()
difficulty_manager = DifficultyManager()

# 初始化session state
if 'user_data' not in st.session_state:
    st.session_state.user_data = data_manager.load_user_data()

if 'current_training' not in st.session_state:
    st.session_state.current_training = None

if 'training_history' not in st.session_state:
    st.session_state.training_history = []

def show_home_page():
    """显示首页"""
    st.title("🧠 脑力训练中心")
    st.markdown("### 基于科学验证的认知训练，提升你的大脑能力")
    
    # 今日推荐训练
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### 🎯 今日推荐训练")
        
        # 获取今日推荐
        today_plan = get_today_recommendation()
        
        if today_plan:
            for module_info in today_plan:
                module_name = module_info['module']
                duration = module_info['duration']
                
                st.button(
                    f"开始 {module_name} 训练 ({duration}分钟)",
                    key=f"start_{module_name}",
                    on_click=start_training,
                    args=(module_name,)
                )
        else:
            st.info("💡 完成基准测试后，系统将为您生成个性化训练计划")
            if st.button("🚀 开始基准测试"):
                start_baseline_test()
    
    with col2:
        st.markdown("#### 📊 训练进度")
        show_training_progress()
    
    # 快速开始区域
    st.markdown("---")
    st.markdown("#### ⚡ 快速开始")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔢 舒尔特表训练", use_container_width=True, key="quick_schulte"):
            start_training("schulte_table")
    
    with col2:
        if st.button("🛑 STOP训练", use_container_width=True, key="quick_stop"):
            start_training("stop_task")
    
    with col3:
        if st.button("🧠 工作记忆训练", use_container_width=True, key="quick_working_memory"):
            start_training("working_memory")

def show_training_progress():
    """显示训练进度"""
    user_data = st.session_state.user_data
    
    # 计算连续训练天数
    if 'training_days' in user_data:
        streak = user_data['training_days']
        st.metric("🔥 连续训练", f"{streak}天")
    else:
        st.metric("🔥 连续训练", "0天")
    
    # 显示最近训练记录
    if 'recent_training' in user_data:
        recent = user_data['recent_training'][-3:]  # 最近3次
        for record in reversed(recent):
            st.caption(f"{record['module']} - {record['performance']}")

def get_today_recommendation():
    """获取今日推荐训练计划"""
    user_data = st.session_state.user_data
    
    # 检查是否需要基准测试
    if 'baseline_completed' not in user_data or not user_data['baseline_completed']:
        return None
    
    # 简单的推荐逻辑：轮换训练模块
    training_modules = ['schulte_table', 'stop_task', 'working_memory']
    
    # 基于上次训练时间决定今日推荐
    last_training_date = user_data.get('last_training_date')
    if last_training_date:
        last_date = datetime.fromisoformat(last_training_date)
        days_since_last = (datetime.now() - last_date).days
        
        # 如果超过2天没训练，推荐基础模块
        if days_since_last > 2:
            return [{'module': 'schulte_table', 'duration': 5}]
    
    # 默认推荐
    return [{'module': 'schulte_table', 'duration': 5}]

def start_baseline_test():
    """开始基准测试"""
    st.session_state.current_training = {
        'type': 'baseline',
        'module': 'schulte_table',
        'start_time': datetime.now()
    }
    st.rerun()

def start_training(module_name):
    """开始训练"""
    st.session_state.current_training = {
        'type': 'training',
        'module': module_name,
        'start_time': datetime.now()
    }
    st.rerun()

def show_training_page():
    """显示训练页面"""
    training_info = st.session_state.current_training
    module_name = training_info['module']
    
    # 显示训练标题
    module_titles = {
        'schulte_table': '🔢 舒尔特表训练',
        'stop_task': '🛑 STOP训练',
        'working_memory': '🧠 工作记忆训练'
    }
    
    st.title(module_titles.get(module_name, '训练'))
    
    # 暂停/继续按钮
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        if st.button("⏸️ 暂停训练", use_container_width=True):
            save_training_session()
            st.session_state.current_training = None
            st.rerun()
    
    # 根据模块类型显示不同的训练界面
    if module_name == 'schulte_table':
        show_schulte_table_training()
    elif module_name == 'stop_task':
        show_stop_task_training()
    elif module_name == 'working_memory':
        show_working_memory_training()

def show_schulte_table_training():
    """显示舒尔特表训练界面"""
    from modules.schulte_table import SchulteTable
    
    # 初始化舒尔特表
    if 'schulte_table' not in st.session_state:
        st.session_state.schulte_table = SchulteTable(size=5)
    
    table = st.session_state.schulte_table
    
    # 显示说明
    st.markdown("### 训练说明")
    st.info("""
    💡 **训练方法**: 按数字1-25的顺序依次点击表格中的数字
    🎯 **训练目标**: 提高视觉搜索速度和注意力集中度
    ⏱️ **计时**: 从点击数字1开始计时
    """)
    
    # 显示表格
    st.markdown("### 舒尔特表")
    
    # 创建5x5表格布局
    numbers = table.numbers
    
    # 使用streamlit的columns创建网格
    cols = st.columns(5)
    
    clicked_numbers = st.session_state.get('clicked_numbers', [])
    
    for i in range(25):
        row = i // 5
        col = i % 5
        
        number = numbers[i]
        is_clicked = number in clicked_numbers
        
        with cols[col]:
            if st.button(
                str(number),
                key=f"cell_{i}",
                disabled=is_clicked,
                use_container_width=True
            ):
                # 处理点击事件
                handle_schulte_click(number)

def handle_schulte_click(number):
    """处理舒尔特表点击事件"""
    if 'clicked_numbers' not in st.session_state:
        st.session_state.clicked_numbers = []
    
    clicked_numbers = st.session_state.clicked_numbers
    
    # 检查点击顺序是否正确
    expected_next = len(clicked_numbers) + 1
    
    if number == expected_next:
        clicked_numbers.append(number)
        st.session_state.clicked_numbers = clicked_numbers
        
        # 如果是第一次点击，开始计时
        if len(clicked_numbers) == 1:
            st.session_state.schulte_start_time = datetime.now()
        
        # 检查是否完成
        if len(clicked_numbers) == 25:
            complete_schulte_training()
        else:
            st.rerun()
    else:
        # 顺序错误
        st.error(f"顺序错误！应该点击数字 {expected_next}")
        st.session_state.clicked_numbers = []
        st.rerun()

def complete_schulte_training():
    """完成舒尔特表训练"""
    end_time = datetime.now()
    start_time = st.session_state.schulte_start_time
    duration = (end_time - start_time).total_seconds()
    
    # 保存训练记录
    record = {
        'module': 'schulte_table',
        'performance': duration,
        'duration': duration,
        'timestamp': datetime.now().isoformat(),
        'size': 5  # 表格大小
    }
    
    data_manager.save_training_record(record)
    
    # 更新用户数据
    user_data = st.session_state.user_data
    user_data['last_training_date'] = datetime.now().isoformat()
    
    # 显示完成信息
    st.success(f"🎉 训练完成！用时: {duration:.2f}秒")
    
    # 显示历史最佳
    best_time = user_data.get('best_schulte_time', float('inf'))
    if duration < best_time:
        st.balloons()
        st.success(f"🏆 新的个人最佳记录！")
        user_data['best_schulte_time'] = duration
    
    # 保存用户数据
    data_manager.save_user_data(user_data)
    st.session_state.user_data = user_data
    
    # 返回首页
    if st.button("🏠 返回首页"):
        st.session_state.current_training = None
        st.session_state.schulte_table = None
        st.session_state.clicked_numbers = None
        st.rerun()

def show_stop_task_training():
    """显示STOP训练界面"""
    st.info("STOP训练模块开发中...")
    
    if st.button("🏠 返回首页"):
        st.session_state.current_training = None
        st.rerun()

def show_working_memory_training():
    """显示工作记忆训练界面"""
    st.info("工作记忆训练模块开发中...")
    
    if st.button("🏠 返回首页"):
        st.session_state.current_training = None
        st.rerun()

def save_training_session():
    """保存训练会话状态"""
    training_info = st.session_state.current_training
    if training_info:
        session_data = {
            'module': training_info['module'],
            'progress': st.session_state.get('clicked_numbers', []),
            'start_time': training_info['start_time'].isoformat(),
            'saved_at': datetime.now().isoformat()
        }
        
        with open('last_session.json', 'w', encoding='utf-8') as f:
            json.dump(session_data, f, ensure_ascii=False)

def main():
    """主程序"""
    
    # 检查是否有未完成的训练会话
    if st.session_state.current_training is None:
        last_session = data_manager.load_last_session()
        if last_session and st.sidebar.button("🔄 继续上次训练"):
            st.session_state.current_training = {
                'type': 'training',
                'module': last_session['module'],
                'start_time': datetime.fromisoformat(last_session['start_time'])
            }
            st.session_state.clicked_numbers = last_session['progress']
            st.rerun()
    
    # 显示侧边栏
    show_sidebar()
    
    # 根据当前状态显示不同页面
    if st.session_state.current_training is not None:
        show_training_page()
    else:
        show_home_page()

def show_sidebar():
    """显示侧边栏"""
    with st.sidebar:
        st.title("🧠 脑力训练")
        
        st.markdown("---")
        st.markdown("### 训练模块")
        
        # 训练模块导航
        if st.button("🔢 舒尔特表", use_container_width=True):
            start_training("schulte_table")
        
        if st.button("🛑 STOP训练", use_container_width=True):
            start_training("stop_task")
        
        if st.button("🧠 工作记忆", use_container_width=True):
            start_training("working_memory")
        
        st.markdown("---")
        st.markdown("### 数据管理")
        
        # 数据导出
        if st.button("📊 导出数据", use_container_width=True):
            data_manager.export_to_csv()
            st.success("数据已导出为 training_data_export.csv")
        
        # 重置数据
        if st.button("🔄 重置数据", use_container_width=True):
            if st.checkbox("确认重置所有数据"):
                data_manager.reset_data()
                st.session_state.user_data = data_manager.load_user_data()
                st.success("数据已重置")
                st.rerun()

if __name__ == "__main__":
    main()