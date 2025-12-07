# -*- coding: utf-8 -*-
"""
数据可视化交互式应用
使用Streamlit框架实现交互式数据可视化界面

功能：
- 左侧导航：7个图表选择
- 中间：主图表显示
- 右上：交互操作按钮
- 右下：数学分析结果图（点击按钮后显示）

依赖：streamlit, pandas, matplotlib, seaborn, plotly, numpy, scipy, statsmodels, sklearn
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
from scipy import stats
from scipy.stats import f_oneway
from sklearn.linear_model import LinearRegression
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import chardet
import os

warnings.filterwarnings('ignore')

# 获取脚本所在目录
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# 设置页面配置
st.set_page_config(
    page_title="数据可视化交互系统",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# ==================== 数据加载函数 ====================

@st.cache_data
def load_continent_data():
    """加载各大洲平均寿命数据"""
    csv_path = os.path.join(SCRIPT_DIR, '世界各大洲平均寿命.csv')
    try:
        df = pd.read_csv(csv_path, encoding='utf-8')
    except:
        try:
            df = pd.read_csv(csv_path, encoding='gbk')
        except:
            with open(csv_path, 'rb') as f:
                encoding = chardet.detect(f.read())['encoding']
            df = pd.read_csv(csv_path, encoding=encoding)
    
    if '时间（年）' in df.columns:
        df = df.rename(columns={'时间（年）': 'Year'})
    df['Year'] = df['Year'].astype(int)
    
    mapping = {
        '美洲': 'Americas',
        '亚洲': 'Asia',
        '欧洲': 'Europe',
        '非洲': 'Africa',
        '大洋洲': 'Oceania'
    }
    df = df.rename(columns={k: v for k, v in mapping.items() if k in df.columns})
    return df

@st.cache_data
def load_global_data():
    """加载全球平均寿命数据"""
    csv_path = os.path.join(SCRIPT_DIR, '全球平均寿命变化.csv')
    try:
        df = pd.read_csv(csv_path, encoding='utf-8')
    except:
        try:
            df = pd.read_csv(csv_path, encoding='gbk')
        except:
            with open(csv_path, 'rb') as f:
                encoding = chardet.detect(f.read())['encoding']
            df = pd.read_csv(csv_path, encoding=encoding)
    
    if '时间（年）' in df.columns:
        df = df.rename(columns={'时间（年）': 'Year'})
    
    # 查找寿命列
    possible_names = ['全球平均寿命（岁）', 'Global']
    life_col = None
    for name in possible_names:
        if name in df.columns:
            life_col = name
            break
    
    if life_col and life_col != 'Life':
        df = df.rename(columns={life_col: 'Life'})
    
    df['Year'] = df['Year'].astype(int)
    df = df.sort_values('Year').reset_index(drop=True)
    return df

@st.cache_data
def load_gender_data():
    """加载男女平均寿命数据"""
    csv_path = os.path.join(SCRIPT_DIR, '男性女性平均寿命.csv')
    try:
        df = pd.read_csv(csv_path, encoding='utf-8')
    except:
        try:
            df = pd.read_csv(csv_path, encoding='gbk')
        except:
            with open(csv_path, 'rb') as f:
                encoding = chardet.detect(f.read())['encoding']
            df = pd.read_csv(csv_path, encoding=encoding)
    
    if '时间（年）' in df.columns:
        df = df.rename(columns={'时间（年）': 'Year'})
    
    # 重命名列 - 尝试多种可能的列名
    male_cols = ['男性（岁）', '男性', 'Male', 'male', '男（岁）']
    female_cols = ['女性（岁）', '女性', 'Female', 'female', '女（岁）']
    
    for col in male_cols:
        if col in df.columns:
            df = df.rename(columns={col: 'Male'})
            break
    
    for col in female_cols:
        if col in df.columns:
            df = df.rename(columns={col: 'Female'})
            break
    
    # 如果重命名失败，尝试模糊匹配
    if 'Male' not in df.columns:
        for col in df.columns:
            if '男' in str(col) and col != 'Year':
                df = df.rename(columns={col: 'Male'})
                break
    
    if 'Female' not in df.columns:
        for col in df.columns:
            if '女' in str(col) and col != 'Year':
                df = df.rename(columns={col: 'Female'})
                break
    
    # 如果还是失败，尝试通过位置匹配
    if 'Male' not in df.columns or 'Female' not in df.columns:
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if len(numeric_cols) >= 2:
            if 'Year' in df.columns:
                remaining_cols = [c for c in numeric_cols if c != 'Year']
                if len(remaining_cols) >= 2:
                    if 'Male' not in df.columns:
                        df = df.rename(columns={remaining_cols[0]: 'Male'})
                    if 'Female' not in df.columns:
                        df = df.rename(columns={remaining_cols[1]: 'Female'})
    
    # 验证必需的列是否存在
    if 'Male' not in df.columns or 'Female' not in df.columns:
        st.error(f"无法找到男性或女性列。当前列名: {list(df.columns)}")
        # 返回一个空DataFrame以避免后续错误
        return pd.DataFrame({'Year': [], 'Male': [], 'Female': []})
    
    df['Year'] = df['Year'].astype(int)
    df = df.sort_values('Year').reset_index(drop=True)
    return df

@st.cache_data
def load_gdp_data():
    """加载GDP和健康支出数据"""
    # 加载GDP数据
    gdp_path = os.path.join(SCRIPT_DIR, '202年不同GDP国家人均寿命.csv')
    try:
        with open(gdp_path, 'rb') as f:
            encoding = chardet.detect(f.read())['encoding']
        gdp_df = pd.read_csv(gdp_path, encoding=encoding)
    except Exception as e:
        st.error(f"加载GDP数据失败: {e}")
        return None, None
    
    # 加载健康支出数据
    health_path = os.path.join(SCRIPT_DIR, '2023年不同健康卫生支出的国家人均寿命.csv')
    try:
        with open(health_path, 'rb') as f:
            encoding = chardet.detect(f.read())['encoding']
        health_df = pd.read_csv(health_path, encoding=encoding)
    except Exception as e:
        st.error(f"加载健康支出数据失败: {e}")
        return gdp_df, None
    
    return gdp_df, health_df

# ==================== 图表1：各大洲平均寿命柱状图 ====================

def plot_chart1_main(df):
    """绘制图表1：各大洲平均寿命柱状图"""
    latest = df[df['Year'] == df['Year'].max()].set_index('Year')
    row = latest.iloc[0]
    data = row.reset_index()
    data.columns = ['Continent', 'LifeExpectancy']
    
    fig = px.bar(
        data, 
        x='Continent', 
        y='LifeExpectancy',
        title=f'Average Life Expectancy by Continent ({df["Year"].max()})',
        labels={'LifeExpectancy': 'Life Expectancy (years)', 'Continent': 'Continent'},
        color='LifeExpectancy',
        color_continuous_scale='Blues',
        text='LifeExpectancy'
    )
    fig.update_traces(texttemplate='%{text:.1f}', textposition='outside')
    fig.update_layout(
        height=500,
        showlegend=False,
        xaxis_title="Continent",
        yaxis_title="Life Expectancy (years)"
    )
    return fig

def chart1_analysis_growth_rate(df):
    """图表1分析：增长率分析"""
    continents = ['Americas', 'Asia', 'Europe', 'Africa', 'Oceania']
    growth_rates = {}
    
    for cont in continents:
        if cont in df.columns:
            series = df[['Year', cont]].set_index('Year')[cont]
            initial = series.iloc[0]
            final = series.iloc[-1]
            growth_rate = ((final - initial) / initial) * 100
            growth_rates[cont] = growth_rate
    
    growth_df = pd.DataFrame(list(growth_rates.items()), columns=['Continent', 'GrowthRate'])
    
    fig = px.bar(
        growth_df,
        x='Continent',
        y='GrowthRate',
        title='Growth Rate Analysis (1961-2023)',
        labels={'GrowthRate': 'Growth Rate (%)', 'Continent': 'Continent'},
        color='GrowthRate',
        color_continuous_scale='Greens',
        text='GrowthRate'
    )
    fig.update_traces(texttemplate='%{text:.2f}%', textposition='outside')
    fig.update_layout(height=400, showlegend=False)
    return fig

def chart1_analysis_statistics(df):
    """图表1分析：统计摘要"""
    latest = df[df['Year'] == df['Year'].max()].set_index('Year')
    row = latest.iloc[0]
    data = row.reset_index()
    data.columns = ['Continent', 'LifeExpectancy']
    
    stats_dict = {
        'Mean': data['LifeExpectancy'].mean(),
        'Median': data['LifeExpectancy'].median(),
        'Std': data['LifeExpectancy'].std(),
        'Variance': data['LifeExpectancy'].var(),
        'Min': data['LifeExpectancy'].min(),
        'Max': data['LifeExpectancy'].max()
    }
    
    # 创建统计摘要表格
    stats_df = pd.DataFrame(list(stats_dict.items()), columns=['Statistic', 'Value'])
    stats_df['Value'] = stats_df['Value'].round(2)
    
    # 创建箱线图
    fig = px.box(
        data,
        y='LifeExpectancy',
        title='Statistical Summary - Box Plot',
        labels={'LifeExpectancy': 'Life Expectancy (years)'}
    )
    fig.update_layout(height=400)
    
    return stats_df, fig

def chart1_analysis_anova(df):
    """图表1分析：方差分析（ANOVA）"""
    continents = ['Americas', 'Asia', 'Europe', 'Africa', 'Oceania']
    groups = []
    
    for cont in continents:
        if cont in df.columns:
            series = df[['Year', cont]].set_index('Year')[cont]
            groups.append(series.values)
    
    if len(groups) >= 2:
        f_stat, p_value = f_oneway(*groups)
        
        # 创建结果可视化
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=['F-statistic', 'P-value'],
            y=[f_stat, p_value * 1000],  # 放大p值以便可视化
            text=[f'{f_stat:.4f}', f'{p_value:.4f}'],
            textposition='outside',
            name='ANOVA Results'
        ))
        fig.update_layout(
            title='ANOVA Analysis Results',
            yaxis_title='Value',
            height=400
        )
        
        result_text = f"F-statistic: {f_stat:.4f}\nP-value: {p_value:.4f}\n"
        if p_value < 0.05:
            result_text += "Result: Significant difference between continents (p < 0.05)"
        else:
            result_text += "Result: No significant difference (p >= 0.05)"
        
        return result_text, fig
    
    return "Insufficient data for ANOVA", None

def render_chart1():
    """渲染图表1页面"""
    st.header("📊 各大洲平均寿命柱状图")
    
    df = load_continent_data()
    
    # 中间：主图表
    col_main = st.columns([2, 1])[0]
    with col_main:
        fig_main = plot_chart1_main(df)
        st.plotly_chart(fig_main, use_container_width=True)
    
    # 右上：操作按钮
    st.sidebar.header("操作选项")
    analysis_option = st.sidebar.radio(
        "选择数学分析",
        ["增长率分析", "统计摘要", "方差分析"],
        key="chart1_analysis"
    )
    
    # 右下：分析结果图
    if analysis_option == "增长率分析":
        st.subheader("增长率分析结果")
        fig_analysis = chart1_analysis_growth_rate(df)
        st.plotly_chart(fig_analysis, use_container_width=True)
    
    elif analysis_option == "统计摘要":
        st.subheader("统计摘要结果")
        stats_df, fig_box = chart1_analysis_statistics(df)
        st.dataframe(stats_df, use_container_width=True)
        st.plotly_chart(fig_box, use_container_width=True)
    
    elif analysis_option == "方差分析":
        st.subheader("方差分析（ANOVA）结果")
        result_text, fig_anova = chart1_analysis_anova(df)
        st.text(result_text)
        if fig_anova:
            st.plotly_chart(fig_anova, use_container_width=True)

# ==================== 图表2：各大洲平均寿命趋势 ====================

def plot_chart2_main(df, selected_continents, selected_decades):
    """绘制图表2：各大洲平均寿命趋势"""
    continents = ['Americas', 'Asia', 'Europe', 'Africa', 'Oceania']
    available_continents = [c for c in continents if c in df.columns]
    
    if not selected_continents:
        selected_continents = available_continents
    
    fig = go.Figure()
    
    for cont in available_continents:
        if cont in selected_continents:
            cont_data = df[['Year', cont]].set_index('Year')[cont]
            # 时间段筛选
            if selected_decades:
                decade_ranges = {
                    '1960s': (1960, 1969),
                    '1970s': (1970, 1979),
                    '1980s': (1980, 1989),
                    '1990s': (1990, 1999),
                    '2000s': (2000, 2009),
                    '2010s': (2010, 2019),
                    '2020s': (2020, 2023)
                }
                filtered_data = cont_data[
                    cont_data.index.isin(range(decade_ranges[selected_decades][0], 
                                               decade_ranges[selected_decades][1] + 1))
                ]
            else:
                filtered_data = cont_data
            
            fig.add_trace(go.Scatter(
                x=filtered_data.index,
                y=filtered_data.values,
                mode='lines+markers',
                name=cont,
                line=dict(width=2)
            ))
    
    # 添加全球平均线（合并的图表4）
    global_df = load_global_data()
    if global_df is not None and 'Life' in global_df.columns:
        fig.add_trace(go.Scatter(
            x=global_df['Year'],
            y=global_df['Life'],
            mode='lines',
            name='Global Average',
            line=dict(width=2, dash='dash', color='gray')
        ))
    
    fig.update_layout(
        title='Life Expectancy by Continent Over Time',
        xaxis_title='Year',
        yaxis_title='Life Expectancy (years)',
        height=600,
        hovermode='x unified'
    )
    
    return fig

def chart2_analysis_trend(df, selected_continents):
    """图表2分析：趋势分析"""
    continents = ['Americas', 'Asia', 'Europe', 'Africa', 'Oceania']
    available_continents = [c for c in continents if c in df.columns]
    
    if not selected_continents:
        selected_continents = available_continents
    
    fig = go.Figure()
    
    for cont in available_continents:
        if cont in selected_continents:
            cont_data = df[['Year', cont]].set_index('Year')[cont]
            x = cont_data.index.values
            y = cont_data.values
            
            # 线性回归
            slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)
            y_pred = slope * x + intercept
            
            # 绘制原始数据
            fig.add_trace(go.Scatter(
                x=x,
                y=y,
                mode='markers',
                name=f'{cont} (Data)',
                opacity=0.6
            ))
            
            # 绘制拟合线
            fig.add_trace(go.Scatter(
                x=x,
                y=y_pred,
                mode='lines',
                name=f'{cont} (Trend, R²={r_value**2:.3f})',
                line=dict(width=2, dash='dash')
            ))
    
    fig.update_layout(
        title='Trend Analysis with Linear Regression',
        xaxis_title='Year',
        yaxis_title='Life Expectancy (years)',
        height=500,
        hovermode='x unified'
    )
    
    return fig

def chart2_analysis_correlation(df):
    """图表2分析：相关性矩阵"""
    continents = ['Americas', 'Asia', 'Europe', 'Africa', 'Oceania']
    available_continents = [c for c in continents if c in df.columns]
    
    # 计算相关性矩阵
    corr_data = df[available_continents].corr()
    
    fig = px.imshow(
        corr_data,
        labels=dict(color="Correlation"),
        x=available_continents,
        y=available_continents,
        color_continuous_scale='RdBu',
        aspect="auto",
        title='Correlation Matrix Between Continents'
    )
    fig.update_layout(height=500)
    
    return fig

def render_chart2():
    """渲染图表2页面"""
    st.header("📈 各大洲平均寿命趋势")
    
    df = load_continent_data()
    
    # 右上：操作按钮
    st.sidebar.header("操作选项")
    
    # 大洲筛选
    continents = ['Americas', 'Asia', 'Europe', 'Africa', 'Oceania']
    available_continents = [c for c in continents if c in df.columns]
    selected_continents = st.sidebar.multiselect(
        "选择大洲",
        available_continents,
        default=available_continents,
        key="chart2_continents"
    )
    
    # 时间段筛选
    decades = ['1960s', '1970s', '1980s', '1990s', '2000s', '2010s', '2020s']
    selected_decade = st.sidebar.selectbox(
        "选择时间段（可选）",
        [None] + decades,
        key="chart2_decade"
    )
    
    # 数学分析选项
    analysis_option = st.sidebar.radio(
        "选择数学分析",
        ["趋势分析", "相关性矩阵"],
        key="chart2_analysis"
    )
    
    # 中间：主图表
    col_main = st.columns([2, 1])[0]
    with col_main:
        fig_main = plot_chart2_main(df, selected_continents, selected_decade)
        st.plotly_chart(fig_main, use_container_width=True)
    
    # 右下：分析结果图
    if analysis_option == "趋势分析":
        st.subheader("趋势分析结果")
        fig_analysis = chart2_analysis_trend(df, selected_continents)
        st.plotly_chart(fig_analysis, use_container_width=True)
    
    elif analysis_option == "相关性矩阵":
        st.subheader("相关性矩阵结果")
        fig_analysis = chart2_analysis_correlation(df)
        st.plotly_chart(fig_analysis, use_container_width=True)

# ==================== 图表3：各大洲与全球差距 ====================

def plot_chart3_main(df, selected_continents):
    """绘制图表3：各大洲与全球差距"""
    continents = ['Americas', 'Asia', 'Europe', 'Africa', 'Oceania']
    available_continents = [c for c in continents if c in df.columns]
    
    # 计算全球平均
    df['Global'] = df[available_continents].mean(axis=1)
    
    # 计算差距
    gap_data = df.copy()
    for cont in available_continents:
        gap_data[f'{cont}_Gap'] = gap_data[cont] - gap_data['Global']
    
    if not selected_continents:
        selected_continents = available_continents
    
    fig = go.Figure()
    
    # 添加零基准线
    fig.add_hline(y=0, line_dash="dash", line_color="black", opacity=0.5)
    
    for cont in available_continents:
        if cont in selected_continents:
            gap_col = f'{cont}_Gap'
            fig.add_trace(go.Scatter(
                x=gap_data['Year'],
                y=gap_data[gap_col],
                mode='lines+markers',
                name=cont,
                line=dict(width=2)
            ))
    
    fig.update_layout(
        title='Gap to Global Average Life Expectancy',
        xaxis_title='Year',
        yaxis_title='Gap (years)',
        height=600,
        hovermode='x unified'
    )
    
    return fig, gap_data

def chart3_analysis_convergence(gap_data, selected_continents):
    """图表3分析：收敛性分析"""
    continents = ['Americas', 'Asia', 'Europe', 'Africa', 'Oceania']
    available_continents = [c for c in continents if c in gap_data.columns]
    
    if not selected_continents:
        selected_continents = available_continents
    
    fig = go.Figure()
    
    for cont in available_continents:
        if cont in selected_continents:
            gap_col = f'{cont}_Gap'
            abs_gap = gap_data[gap_col].abs()
            
            fig.add_trace(go.Scatter(
                x=gap_data['Year'],
                y=abs_gap,
                mode='lines+markers',
                name=f'{cont} (Absolute Gap)',
                line=dict(width=2)
            ))
    
    fig.add_hline(y=0, line_dash="dash", line_color="red", opacity=0.5)
    fig.update_layout(
        title='Convergence Analysis (Absolute Gap to Zero)',
        xaxis_title='Year',
        yaxis_title='Absolute Gap (years)',
        height=500,
        hovermode='x unified'
    )
    
    return fig

def chart3_analysis_variance(gap_data, selected_continents):
    """图表3分析：方差分析"""
    continents = ['Americas', 'Asia', 'Europe', 'Africa', 'Oceania']
    available_continents = [c for c in continents if c in gap_data.columns]
    
    if not selected_continents:
        selected_continents = available_continents
    
    variances = {}
    for cont in available_continents:
        if cont in selected_continents:
            gap_col = f'{cont}_Gap'
            variances[cont] = gap_data[gap_col].var()
    
    var_df = pd.DataFrame(list(variances.items()), columns=['Continent', 'Variance'])
    
    fig = px.bar(
        var_df,
        x='Continent',
        y='Variance',
        title='Variance Analysis of Gaps',
        labels={'Variance': 'Variance', 'Continent': 'Continent'},
        color='Variance',
        color_continuous_scale='Oranges'
    )
    fig.update_layout(height=400, showlegend=False)
    
    return fig

def render_chart3():
    """渲染图表3页面"""
    st.header("📉 各大洲与全球差距")
    
    df = load_continent_data()
    
    # 右上：操作按钮
    st.sidebar.header("操作选项")
    
    continents = ['Americas', 'Asia', 'Europe', 'Africa', 'Oceania']
    available_continents = [c for c in continents if c in df.columns]
    selected_continents = st.sidebar.multiselect(
        "选择大洲",
        available_continents,
        default=available_continents,
        key="chart3_continents"
    )
    
    analysis_option = st.sidebar.radio(
        "选择数学分析",
        ["收敛性分析", "方差分析"],
        key="chart3_analysis"
    )
    
    # 中间：主图表
    col_main = st.columns([2, 1])[0]
    with col_main:
        fig_main, gap_data = plot_chart3_main(df, selected_continents)
        st.plotly_chart(fig_main, use_container_width=True)
    
    # 右下：分析结果图
    if analysis_option == "收敛性分析":
        st.subheader("收敛性分析结果")
        fig_analysis = chart3_analysis_convergence(gap_data, selected_continents)
        st.plotly_chart(fig_analysis, use_container_width=True)
    
    elif analysis_option == "方差分析":
        st.subheader("方差分析结果")
        fig_analysis = chart3_analysis_variance(gap_data, selected_continents)
        st.plotly_chart(fig_analysis, use_container_width=True)

# ==================== 图表5：全球年度变化 ====================

def plot_chart5_main(df):
    """绘制图表5：全球年度变化"""
    df2 = df.copy()
    df2['Diff'] = df2['Life'].diff()
    df2 = df2.dropna()
    
    colors = ['red' if x < 0 else 'green' for x in df2['Diff']]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df2['Year'],
        y=df2['Diff'],
        marker_color=colors,
        name='Yearly Change'
    ))
    
    fig.add_hline(y=0, line_dash="dash", line_color="black", opacity=0.5)
    
    fig.update_layout(
        title='Yearly Change in Global Life Expectancy',
        xaxis_title='Year',
        yaxis_title='Change (years)',
        height=500,
        showlegend=False
    )
    
    return fig, df2

def chart5_analysis_distribution(df2):
    """图表5分析：分布分析"""
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=df2['Diff'],
        nbinsx=20,
        name='Distribution',
        marker_color='skyblue'
    ))
    
    # 添加正态分布拟合
    mu, sigma = df2['Diff'].mean(), df2['Diff'].std()
    x_norm = np.linspace(df2['Diff'].min(), df2['Diff'].max(), 100)
    y_norm = stats.norm.pdf(x_norm, mu, sigma) * len(df2) * (df2['Diff'].max() - df2['Diff'].min()) / 20
    
    fig.add_trace(go.Scatter(
        x=x_norm,
        y=y_norm,
        mode='lines',
        name='Normal Fit',
        line=dict(color='red', width=2, dash='dash')
    ))
    
    fig.update_layout(
        title='Distribution Analysis of Yearly Changes',
        xaxis_title='Change (years)',
        yaxis_title='Frequency',
        height=400
    )
    
    return fig

def chart5_analysis_outliers(df2):
    """图表5分析：异常值检测"""
    # 使用IQR方法检测异常值
    Q1 = df2['Diff'].quantile(0.25)
    Q3 = df2['Diff'].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    
    df2['IsOutlier'] = (df2['Diff'] < lower_bound) | (df2['Diff'] > upper_bound)
    
    fig = go.Figure()
    
    # 正常值
    normal_data = df2[~df2['IsOutlier']]
    fig.add_trace(go.Scatter(
        x=normal_data['Year'],
        y=normal_data['Diff'],
        mode='markers',
        name='Normal',
        marker=dict(color='blue', size=8)
    ))
    
    # 异常值
    outlier_data = df2[df2['IsOutlier']]
    if len(outlier_data) > 0:
        fig.add_trace(go.Scatter(
            x=outlier_data['Year'],
            y=outlier_data['Diff'],
            mode='markers',
            name='Outlier',
            marker=dict(color='red', size=12, symbol='x')
        ))
    
    fig.update_layout(
        title='Outlier Detection (IQR Method)',
        xaxis_title='Year',
        yaxis_title='Change (years)',
        height=400
    )
    
    return fig, outlier_data

def chart5_analysis_statistics(df2):
    """图表5分析：统计摘要"""
    stats_dict = {
        'Mean': df2['Diff'].mean(),
        'Median': df2['Diff'].median(),
        'Std': df2['Diff'].std(),
        'Min': df2['Diff'].min(),
        'Max': df2['Diff'].max(),
        'Q1': df2['Diff'].quantile(0.25),
        'Q3': df2['Diff'].quantile(0.75)
    }
    
    stats_df = pd.DataFrame(list(stats_dict.items()), columns=['Statistic', 'Value'])
    stats_df['Value'] = stats_df['Value'].round(3)
    
    # 箱线图
    fig = px.box(
        df2,
        y='Diff',
        title='Statistical Summary - Box Plot',
        labels={'Diff': 'Change (years)'}
    )
    fig.update_layout(height=400)
    
    return stats_df, fig

def render_chart5():
    """渲染图表5页面"""
    st.header("📊 全球年度变化")
    
    df = load_global_data()
    
    # 右上：操作按钮
    st.sidebar.header("操作选项")
    analysis_option = st.sidebar.radio(
        "选择数学分析",
        ["分布分析", "异常值检测", "统计摘要"],
        key="chart5_analysis"
    )
    
    # 中间：主图表
    col_main = st.columns([2, 1])[0]
    with col_main:
        fig_main, df2 = plot_chart5_main(df)
        st.plotly_chart(fig_main, use_container_width=True)
    
    # 右下：分析结果图
    if analysis_option == "分布分析":
        st.subheader("分布分析结果")
        fig_analysis = chart5_analysis_distribution(df2)
        st.plotly_chart(fig_analysis, use_container_width=True)
    
    elif analysis_option == "异常值检测":
        st.subheader("异常值检测结果")
        fig_analysis, outlier_data = chart5_analysis_outliers(df2)
        st.plotly_chart(fig_analysis, use_container_width=True)
        if len(outlier_data) > 0:
            st.write("检测到的异常年份：")
            st.dataframe(outlier_data[['Year', 'Diff']], use_container_width=True)
    
    elif analysis_option == "统计摘要":
        st.subheader("统计摘要结果")
        stats_df, fig_box = chart5_analysis_statistics(df2)
        st.dataframe(stats_df, use_container_width=True)
        st.plotly_chart(fig_box, use_container_width=True)

# ==================== 图表6：全球滚动平均 ====================

def plot_chart6_main(df, window_size):
    """绘制图表6：全球滚动平均"""
    df2 = df.copy()
    df2['Rolling'] = df2['Life'].rolling(window=window_size, center=True, min_periods=1).mean()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df2['Year'],
        y=df2['Life'],
        mode='lines+markers',
        name='Yearly',
        opacity=0.4,
        line=dict(width=1)
    ))
    fig.add_trace(go.Scatter(
        x=df2['Year'],
        y=df2['Rolling'],
        mode='lines',
        name=f'{window_size}-yr Rolling Avg',
        line=dict(width=2, color='orange')
    ))
    
    fig.update_layout(
        title=f'Global Life Expectancy and {window_size}-Year Rolling Average',
        xaxis_title='Year',
        yaxis_title='Life Expectancy (years)',
        height=500
    )
    
    return fig, df2

def chart6_analysis_smoothing_effect(df):
    """图表6分析：平滑效果对比"""
    windows = [3, 5, 7, 10]
    fig = go.Figure()
    
    # 原始数据
    fig.add_trace(go.Scatter(
        x=df['Year'],
        y=df['Life'],
        mode='lines',
        name='Original',
        opacity=0.3,
        line=dict(width=1)
    ))
    
    # 不同窗口的滚动平均
    for window in windows:
        rolling = df['Life'].rolling(window=window, center=True, min_periods=1).mean()
        fig.add_trace(go.Scatter(
            x=df['Year'],
            y=rolling,
            mode='lines',
            name=f'{window}-year',
            line=dict(width=2)
        ))
    
    fig.update_layout(
        title='Smoothing Effect Comparison',
        xaxis_title='Year',
        yaxis_title='Life Expectancy (years)',
        height=500
    )
    
    return fig

def chart6_analysis_trend_decomposition(df):
    """图表6分析：趋势分解"""
    # 简单的时间序列分解
    try:
        from statsmodels.tsa.seasonal import seasonal_decompose
    except ImportError:
        st.error("需要安装 statsmodels 库: pip install statsmodels")
        return None
    
    try:
        # 确保数据是等间隔的
        df_sorted = df.sort_values('Year').reset_index(drop=True)
        decomposition = seasonal_decompose(
            df_sorted['Life'].values,
            model='additive',
            period=min(10, len(df_sorted) // 2)
        )
        
        fig = make_subplots(
            rows=4, cols=1,
            subplot_titles=('Original', 'Trend', 'Seasonal', 'Residual'),
            vertical_spacing=0.1
        )
        
        fig.add_trace(go.Scatter(x=df_sorted['Year'], y=df_sorted['Life'], name='Original'), row=1, col=1)
        fig.add_trace(go.Scatter(x=df_sorted['Year'], y=decomposition.trend, name='Trend'), row=2, col=1)
        fig.add_trace(go.Scatter(x=df_sorted['Year'], y=decomposition.seasonal, name='Seasonal'), row=3, col=1)
        fig.add_trace(go.Scatter(x=df_sorted['Year'], y=decomposition.resid, name='Residual'), row=4, col=1)
        
        fig.update_layout(height=800, title_text="Trend Decomposition")
        
        return fig
    except Exception as e:
        st.warning(f"趋势分解失败: {e}")
        return None

def render_chart6():
    """渲染图表6页面"""
    st.header("📈 全球滚动平均")
    
    df = load_global_data()
    
    # 右上：操作按钮
    st.sidebar.header("操作选项")
    
    window_size = st.sidebar.selectbox(
        "滚动窗口大小",
        [3, 5, 7, 10],
        index=1,  # 默认5年
        key="chart6_window"
    )
    
    analysis_option = st.sidebar.radio(
        "选择数学分析",
        ["平滑效果对比", "趋势分解"],
        key="chart6_analysis"
    )
    
    # 中间：主图表
    col_main = st.columns([2, 1])[0]
    with col_main:
        fig_main, df2 = plot_chart6_main(df, window_size)
        st.plotly_chart(fig_main, use_container_width=True)
    
    # 右下：分析结果图
    if analysis_option == "平滑效果对比":
        st.subheader("平滑效果对比结果")
        fig_analysis = chart6_analysis_smoothing_effect(df)
        st.plotly_chart(fig_analysis, use_container_width=True)
    
    elif analysis_option == "趋势分解":
        st.subheader("趋势分解结果")
        fig_analysis = chart6_analysis_trend_decomposition(df)
        if fig_analysis:
            st.plotly_chart(fig_analysis, use_container_width=True)

# ==================== 图表7：男女平均寿命对比 ====================

def plot_chart7_main(df):
    """绘制图表7：男女平均寿命对比"""
    # 检查必需的列
    if 'Male' not in df.columns or 'Female' not in df.columns:
        st.error(f"数据缺少必需的列。当前列名: {list(df.columns)}")
        return go.Figure()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df['Year'],
        y=df['Male'],
        mode='lines+markers',
        name='Male',
        line=dict(width=2, color='blue'),
        marker=dict(symbol='circle')
    ))
    fig.add_trace(go.Scatter(
        x=df['Year'],
        y=df['Female'],
        mode='lines+markers',
        name='Female',
        line=dict(width=2, color='red'),
        marker=dict(symbol='square')
    ))
    
    fig.update_layout(
        title='Global Male and Female Average Life Expectancy Trend',
        xaxis_title='Year',
        yaxis_title='Life Expectancy (years)',
        height=500
    )
    
    return fig

def chart7_analysis_gap(df):
    """图表7分析：差距分析"""
    df['Gap'] = df['Female'] - df['Male']
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df['Year'],
        y=df['Gap'],
        mode='lines+markers',
        name='Gender Gap (Female - Male)',
        fill='tozeroy',
        line=dict(width=2, color='purple')
    ))
    
    fig.update_layout(
        title='Gender Gap Analysis Over Time',
        xaxis_title='Year',
        yaxis_title='Gap (years)',
        height=400
    )
    
    return fig

def chart7_analysis_growth_rate(df):
    """图表7分析：增长率对比"""
    # 计算增长率
    male_growth = ((df['Male'].iloc[-1] - df['Male'].iloc[0]) / df['Male'].iloc[0]) * 100
    female_growth = ((df['Female'].iloc[-1] - df['Female'].iloc[0]) / df['Female'].iloc[0]) * 100
    
    growth_df = pd.DataFrame({
        'Gender': ['Male', 'Female'],
        'GrowthRate': [male_growth, female_growth]
    })
    
    fig = px.bar(
        growth_df,
        x='Gender',
        y='GrowthRate',
        title='Growth Rate Comparison (1961-2023)',
        labels={'GrowthRate': 'Growth Rate (%)', 'Gender': 'Gender'},
        color='Gender',
        color_discrete_map={'Male': 'blue', 'Female': 'red'}
    )
    fig.update_traces(texttemplate='%{y:.2f}%', textposition='outside')
    fig.update_layout(height=400, showlegend=False)
    
    return fig

def chart7_analysis_correlation(df):
    """图表7分析：相关性分析"""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df['Male'],
        y=df['Female'],
        mode='markers',
        name='Data Points',
        marker=dict(size=8, opacity=0.6)
    ))
    
    # 添加回归线
    slope, intercept, r_value, p_value, std_err = stats.linregress(df['Male'], df['Female'])
    x_line = np.linspace(df['Male'].min(), df['Male'].max(), 100)
    y_line = slope * x_line + intercept
    
    fig.add_trace(go.Scatter(
        x=x_line,
        y=y_line,
        mode='lines',
        name=f'Regression (R²={r_value**2:.3f})',
        line=dict(width=2, dash='dash', color='red')
    ))
    
    fig.update_layout(
        title='Correlation Analysis: Male vs Female',
        xaxis_title='Male Life Expectancy (years)',
        yaxis_title='Female Life Expectancy (years)',
        height=400
    )
    
    return fig

def render_chart7():
    """渲染图表7页面"""
    st.header("👥 男女平均寿命对比")
    
    df = load_gender_data()
    
    # 右上：操作按钮
    st.sidebar.header("操作选项")
    analysis_option = st.sidebar.radio(
        "选择数学分析",
        ["差距分析", "增长率对比", "相关性分析"],
        key="chart7_analysis"
    )
    
    # 中间：主图表
    col_main = st.columns([2, 1])[0]
    with col_main:
        fig_main = plot_chart7_main(df)
        st.plotly_chart(fig_main, use_container_width=True)
    
    # 右下：分析结果图
    if analysis_option == "差距分析":
        st.subheader("差距分析结果")
        fig_analysis = chart7_analysis_gap(df)
        st.plotly_chart(fig_analysis, use_container_width=True)
    
    elif analysis_option == "增长率对比":
        st.subheader("增长率对比结果")
        fig_analysis = chart7_analysis_growth_rate(df)
        st.plotly_chart(fig_analysis, use_container_width=True)
    
    elif analysis_option == "相关性分析":
        st.subheader("相关性分析结果")
        fig_analysis = chart7_analysis_correlation(df)
        st.plotly_chart(fig_analysis, use_container_width=True)

# ==================== 图表8：GDP健康支出气泡图 ====================

def plot_chart8_main(gdp_df, health_df, selected_continents, gdp_range, life_range):
    """绘制图表8：GDP健康支出气泡图"""
    # 合并数据
    if gdp_df is None or health_df is None:
        return None
    
    # 尝试匹配国家列
    country_col_gdp = None
    country_col_health = None
    
    for col in gdp_df.columns:
        if '国家' in str(col) or 'country' in str(col).lower():
            country_col_gdp = col
            break
    
    for col in health_df.columns:
        if '国家' in str(col) or 'country' in str(col).lower():
            country_col_health = col
            break
    
    if country_col_gdp is None or country_col_health is None:
        st.error("无法找到国家列")
        return None
    
    # 合并数据
    merged_df = pd.merge(
        gdp_df,
        health_df,
        left_on=country_col_gdp,
        right_on=country_col_health,
        how='inner'
    )
    
    # 初始化 continent_col（必须在函数开头初始化）
    continent_col = None
    
    # 查找大洲列（无论是否筛选都需要查找，用于后续的color参数）
    for col in merged_df.columns:
        if '大洲' in str(col) or 'continent' in str(col).lower():
            continent_col = col
            break
    
    # 筛选
    if selected_continents and continent_col:
        merged_df = merged_df[merged_df[continent_col].isin(selected_continents)]
    
    # GDP和寿命范围筛选
    gdp_col = None
    life_col = None
    health_col = None
    
    for col in merged_df.columns:
        if 'gdp' in str(col).lower() or 'GDP' in str(col):
            gdp_col = col
        if ('寿命' in str(col) or 'life' in str(col).lower()) and 'year' not in str(col).lower():
            life_col = col
        if '健康' in str(col) or 'health' in str(col).lower():
            health_col = col
    
    if gdp_col and life_col:
        merged_df = merged_df[
            (merged_df[gdp_col] >= gdp_range[0]) &
            (merged_df[gdp_col] <= gdp_range[1]) &
            (merged_df[life_col] >= life_range[0]) &
            (merged_df[life_col] <= life_range[1])
        ]
        
        if health_col:
            fig = px.scatter(
                merged_df,
                x=gdp_col,
                y=life_col,
                size=health_col,
                color=continent_col if continent_col else None,
                hover_name=country_col_gdp,
                title='GDP, Health Expenditure, and Life Expectancy Relationship',
                labels={
                    gdp_col: 'GDP per capita (USD)',
                    life_col: 'Life Expectancy (years)',
                    health_col: 'Health Expenditure'
                },
                size_max=60
            )
        else:
            fig = px.scatter(
                merged_df,
                x=gdp_col,
                y=life_col,
                color=continent_col if continent_col else None,
                hover_name=country_col_gdp,
                title='GDP and Life Expectancy Relationship',
                labels={
                    gdp_col: 'GDP per capita (USD)',
                    life_col: 'Life Expectancy (years)'
                }
            )
        
        fig.update_layout(height=600)
        return fig
    
    return None

def _merge_gdp_health_data(gdp_df, health_df):
    """辅助函数：合并GDP和健康支出数据"""
    if gdp_df is None or health_df is None:
        return None, None, None, None, None
    
    # 尝试匹配国家列
    country_col_gdp = None
    country_col_health = None
    
    for col in gdp_df.columns:
        if '国家' in str(col) or 'country' in str(col).lower():
            country_col_gdp = col
            break
    
    for col in health_df.columns:
        if '国家' in str(col) or 'country' in str(col).lower():
            country_col_health = col
            break
    
    if country_col_gdp is None or country_col_health is None:
        return None, None, None, None, None
    
    # 合并数据
    merged_df = pd.merge(
        gdp_df,
        health_df,
        left_on=country_col_gdp,
        right_on=country_col_health,
        how='inner'
    )
    
    # 查找列
    gdp_col = None
    life_col = None
    health_col = None
    
    for col in merged_df.columns:
        if 'gdp' in str(col).lower() or 'GDP' in str(col):
            gdp_col = col
        if ('寿命' in str(col) or 'life' in str(col).lower()) and 'year' not in str(col).lower():
            life_col = col
        if '健康' in str(col) or 'health' in str(col).lower():
            health_col = col
    
    return merged_df, gdp_col, life_col, health_col, country_col_gdp

def chart8_analysis_correlation(gdp_df, health_df):
    """图表8分析：相关性分析"""
    merged_df, gdp_col, life_col, health_col, country_col = _merge_gdp_health_data(gdp_df, health_df)
    
    if merged_df is None or gdp_col is None or life_col is None:
        st.error("无法合并数据或找到必要的列")
        return None
    
    # 选择数值列进行相关性分析
    numeric_cols = []
    col_names = []
    
    if gdp_col:
        numeric_cols.append(gdp_col)
        col_names.append('GDP per capita')
    if life_col:
        numeric_cols.append(life_col)
        col_names.append('Life Expectancy')
    if health_col:
        numeric_cols.append(health_col)
        col_names.append('Health Expenditure')
    
    if len(numeric_cols) < 2:
        st.error("需要至少两个数值列进行相关性分析")
        return None
    
    # 计算相关性矩阵
    corr_data = merged_df[numeric_cols].corr()
    
    # 创建热力图
    fig = px.imshow(
        corr_data,
        labels=dict(color="Correlation"),
        x=col_names,
        y=col_names,
        color_continuous_scale='RdBu',
        aspect="auto",
        title='Correlation Matrix: GDP, Life Expectancy, and Health Expenditure',
        text_auto='.3f'
    )
    fig.update_layout(height=500)
    
    return fig

def chart8_analysis_regression(gdp_df, health_df):
    """图表8分析：回归分析"""
    merged_df, gdp_col, life_col, health_col, country_col = _merge_gdp_health_data(gdp_df, health_df)
    
    if merged_df is None or gdp_col is None or life_col is None:
        st.error("无法合并数据或找到必要的列")
        return None
    
    # 清理数据（移除缺失值）
    analysis_df = merged_df[[gdp_col, life_col]].dropna()
    
    if len(analysis_df) < 2:
        st.error("数据不足，无法进行回归分析")
        return None
    
    # 线性回归：寿命 vs GDP
    X = analysis_df[gdp_col].values.reshape(-1, 1)
    y = analysis_df[life_col].values
    
    model = LinearRegression()
    model.fit(X, y)
    y_pred = model.predict(X)
    
    r_squared = model.score(X, y)
    
    # 创建散点图和回归线
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=analysis_df[gdp_col],
        y=analysis_df[life_col],
        mode='markers',
        name='Data Points',
        marker=dict(size=8, opacity=0.6, color='blue')
    ))
    
    # 按GDP排序以绘制平滑的回归线
    sorted_df = analysis_df.sort_values(gdp_col)
    X_sorted = sorted_df[gdp_col].values.reshape(-1, 1)
    y_pred_sorted = model.predict(X_sorted)
    
    fig.add_trace(go.Scatter(
        x=sorted_df[gdp_col],
        y=y_pred_sorted,
        mode='lines',
        name=f'Linear Regression (R²={r_squared:.3f})',
        line=dict(width=2, color='red', dash='dash')
    ))
    
    fig.update_layout(
        title='Regression Analysis: Life Expectancy vs GDP per capita',
        xaxis_title='GDP per capita (USD)',
        yaxis_title='Life Expectancy (years)',
        height=500
    )
    
    # 显示回归方程
    slope = model.coef_[0]
    intercept = model.intercept_
    st.info(f"回归方程: Life Expectancy = {slope:.6f} × GDP + {intercept:.2f}\nR² = {r_squared:.4f}")
    
    return fig

def chart8_analysis_clustering(gdp_df, health_df):
    """图表8分析：聚类分析"""
    merged_df, gdp_col, life_col, health_col, country_col = _merge_gdp_health_data(gdp_df, health_df)
    
    if merged_df is None or gdp_col is None or life_col is None:
        st.error("无法合并数据或找到必要的列")
        return None
    
    # 准备聚类数据
    cluster_features = [gdp_col, life_col]
    if health_col:
        cluster_features.append(health_col)
    
    cluster_df = merged_df[cluster_features].dropna()
    
    if len(cluster_df) < 3:
        st.error("数据不足，无法进行聚类分析")
        return None
    
    # 标准化数据
    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(cluster_df)
    
    # K-means聚类（3-5个聚类）
    n_clusters = min(5, len(cluster_df) // 3)  # 确保每个聚类至少有3个点
    n_clusters = max(2, n_clusters)  # 至少2个聚类
    
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    cluster_labels = kmeans.fit_predict(scaled_data)
    
    cluster_df = cluster_df.copy()
    cluster_df['Cluster'] = cluster_labels
    
    # 创建散点图（使用GDP和寿命）
    fig = px.scatter(
        cluster_df,
        x=gdp_col,
        y=life_col,
        color='Cluster',
        title=f'K-means Clustering (n={n_clusters}): GDP vs Life Expectancy',
        labels={
            gdp_col: 'GDP per capita (USD)',
            life_col: 'Life Expectancy (years)'
        },
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    fig.update_layout(height=500)
    
    # 显示聚类统计
    cluster_stats = cluster_df.groupby('Cluster')[cluster_features].mean()
    st.dataframe(cluster_stats, use_container_width=True)
    
    return fig

def render_chart8():
    """渲染图表8页面"""
    st.header("💰 GDP健康支出关系")
    
    gdp_df, health_df = load_gdp_data()
    
    if gdp_df is None or health_df is None:
        st.error("数据加载失败，请检查CSV文件")
        return
    
    # 右上：操作按钮
    st.sidebar.header("操作选项")
    
    # 大洲筛选（需要从数据中获取）
    continents = ['美洲', '亚洲', '欧洲', '非洲', '大洋洲', '北美洲', '南美洲']
    selected_continents = st.sidebar.multiselect(
        "选择大洲",
        continents,
        key="chart8_continents"
    )
    
    # GDP范围
    gdp_range = st.sidebar.slider(
        "GDP范围 (USD)",
        0, 150000, (0, 150000),
        key="chart8_gdp"
    )
    
    # 寿命范围
    life_range = st.sidebar.slider(
        "寿命范围 (years)",
        20, 90, (20, 90),
        key="chart8_life"
    )
    
    analysis_option = st.sidebar.radio(
        "选择数学分析",
        ["相关性分析", "回归分析", "聚类分析"],
        key="chart8_analysis"
    )
    
    # 中间：主图表
    col_main = st.columns([2, 1])[0]
    with col_main:
        fig_main = plot_chart8_main(gdp_df, health_df, selected_continents, gdp_range, life_range)
        if fig_main:
            st.plotly_chart(fig_main, use_container_width=True)
        else:
            st.warning("无法绘制图表，请检查数据格式")
    
    # 右下：分析结果图
    if analysis_option == "相关性分析":
        st.subheader("相关性分析结果")
        fig_analysis = chart8_analysis_correlation(gdp_df, health_df)
        if fig_analysis:
            st.plotly_chart(fig_analysis, use_container_width=True)
    
    elif analysis_option == "回归分析":
        st.subheader("回归分析结果")
        fig_analysis = chart8_analysis_regression(gdp_df, health_df)
        if fig_analysis:
            st.plotly_chart(fig_analysis, use_container_width=True)
    
    elif analysis_option == "聚类分析":
        st.subheader("聚类分析结果")
        fig_analysis = chart8_analysis_clustering(gdp_df, health_df)
        if fig_analysis:
            st.plotly_chart(fig_analysis, use_container_width=True)

# ==================== 主程序 ====================

def main():
    """主函数"""
    # 标题
    st.title("📊 数据可视化交互系统")
    st.markdown("---")
    
    # 左侧导航栏
    st.sidebar.title("📑 导航")
    
    chart_options = {
        "图表1: 各大洲平均寿命柱状图": render_chart1,
        "图表2: 各大洲平均寿命趋势": render_chart2,
        "图表3: 各大洲与全球差距": render_chart3,
        "图表5: 全球年度变化": render_chart5,
        "图表6: 全球滚动平均": render_chart6,
        "图表7: 男女平均寿命对比": render_chart7,
        "图表8: GDP健康支出关系": render_chart8
    }
    
    selected_chart = st.sidebar.radio(
        "选择图表",
        list(chart_options.keys()),
        key="main_navigation"
    )
    
    # 渲染选中的图表
    chart_options[selected_chart]()

if __name__ == "__main__":
    main()