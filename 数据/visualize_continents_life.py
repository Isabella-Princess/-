# -*- coding: utf-8 -*-
"""
Visualize average life expectancy by continent.

- Bar chart for the latest year (compare continents)
- Multi-line chart for life expectancy over time

Outputs: bar_life_by_continent.png, lines_life_by_continent.png, gap_life_by_continent.png

Dependencies: pandas, matplotlib, seaborn
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.font_manager as fm

# Use a common Matplotlib font (DejaVu Sans) which includes many glyphs
plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


def load_data(csv_path):
    df = pd.read_csv(csv_path)
    # 将时间列重命名为 Year 或保留中文
    if '时间（年）' in df.columns:
        df = df.rename(columns={'时间（年）': 'Year'})
    # 确保 Year 为整数
    df['Year'] = df['Year'].astype(int)
    # Rename Chinese continent names to English to avoid font issues in plots
    mapping = {
        '美洲': 'Americas',
        '亚洲': 'Asia',
        '欧洲': 'Europe',
        '非洲': 'Africa',
        '大洋洲': 'Oceania'
    }
    df = df.rename(columns={k: v for k, v in mapping.items() if k in df.columns})
    return df


def plot_latest_bar(df, out_path):
    latest = df[df['Year'] == df['Year'].max()].set_index('Year')
    row = latest.iloc[0]
    # 将大洲名和数值组成 DataFrame
    data = row.reset_index()
    data.columns = ['Continent', 'LifeExpectancy']

    plt.figure(figsize=(8, 5))
    sns.set_style('whitegrid')
    ax = sns.barplot(x='Continent', y='LifeExpectancy', data=data, palette='pastel')
    ax.set_title(f'Average Life Expectancy by Continent ({df["Year"].max()})')
    ax.set_ylabel('Life Expectancy (years)')
    for p in ax.patches:
        ax.annotate(f"{p.get_height():.1f}", (p.get_x() + p.get_width() / 2., p.get_height()),
                    ha='center', va='bottom', fontsize=9)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_lines(df, out_path):
    plt.figure(figsize=(12, 7))
    sns.set_style('whitegrid')
    # 将数据转换为长表格以便绘制
    long = df.melt(id_vars='Year', var_name='Continent', value_name='Life')
    ax = sns.lineplot(data=long, x='Year', y='Life', hue='Continent', marker='o')
    ax.set_title('Life Expectancy by Continent Over Time (with annotations)')
    ax.set_ylabel('Life Expectancy (years)')

    # 添加 1990s 和 2000s 区间高亮
    ax.axvspan(1990, 1999, color='grey', alpha=0.12)
    ax.text(1994.5, ax.get_ylim()[1] - 1.5, '1990s', horizontalalignment='center')
    ax.axvspan(2000, 2009, color='grey', alpha=0.08)
    ax.text(2004.5, ax.get_ylim()[1] - 1.5, '2000s', horizontalalignment='center')

    # 添加 2020 年垂直线（疫情拐点）
    ax.axvline(2020, color='red', linestyle='--', linewidth=1)
    ax.text(2020 + 0.3, ax.get_ylim()[0] + 1, '2020 (COVID-19)', color='red')

    # 标注每个大洲最大增长年和最大跌幅年
    continents = [c for c in df.columns if c != 'Year']
    for cont in continents:
        series = df[['Year', cont]].set_index('Year')[cont]
        # 计算逐年差分
        diff = series.diff()
        # 最大增长
        if diff.dropna().empty:
            continue
        max_inc_year = int(diff.idxmax())
        max_inc_val = series.loc[max_inc_year]
        min_inc_year = int(diff.idxmin())
        min_inc_val = series.loc[min_inc_year]
    ax.annotate(f'+Δ {max_inc_year}', xy=(max_inc_year, max_inc_val), xytext=(max_inc_year+1, max_inc_val+1.0),
            arrowprops=dict(arrowstyle='->', color='black'), fontsize=8)
    ax.annotate(f'-Δ {min_inc_year}', xy=(min_inc_year, min_inc_val), xytext=(min_inc_year+1, min_inc_val-1.5),
            arrowprops=dict(arrowstyle='->', color='black'), fontsize=8)

    # 在每条线的最后一个点右侧添加大洲名称的颜色标签
    continents = [c for c in df.columns if c != 'Year']
    # 获取当前图例颜色映射
    lines = ax.get_lines()
    # 为避免标签被裁剪，延展 x 轴右侧一点
    xmin, xmax = ax.get_xlim()
    ax.set_xlim(xmin, xmax + 3)
    palette = sns.color_palette()
    # 建立颜色映射：使用 matplotlib 里的线颜色
    for cont in continents:
        cont_data = df[['Year', cont]].set_index('Year')[cont]
        last_year = cont_data.index.max()
        last_val = cont_data.loc[last_year]
        # 找到该大洲在线条对象中的颜色（通过匹配名字）
        try:
            line = next(l for l in lines if l.get_label() == cont)
            color = line.get_color()
        except StopIteration:
            color = None
        ax.text(last_year + 1.2, last_val, cont, color=color, fontsize=9, verticalalignment='center')

    plt.legend(title='大洲')
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_continent_minus_global(df, out_path):
    # 计算全球平均（按年各大洲的平均）
    continents = [c for c in df.columns if c != 'Year']
    df['Global'] = df[continents].mean(axis=1)
    long = df.melt(id_vars='Year', var_name='Continent', value_name='Life')
    # 将全球平均合并到长表格并计算差值
    global_df = df[['Year', 'Global']]
    merged = pd.merge(long, global_df, on='Year')
    merged['Gap'] = merged['Life'] - merged['Global']

    plt.figure(figsize=(12, 7))
    sns.set_style('whitegrid')
    ax = sns.lineplot(data=merged, x='Year', y='Gap', hue='Continent', marker='o')
    ax.axhline(0, color='black', linewidth=0.8)
    ax.set_title('Gap to Global Average Life Expectancy (Life - Global)')
    ax.set_ylabel('Gap (years)')

    # 在右侧为每条线加上对应大洲名称（颜色一致）
    lines = ax.get_lines()
    xmin, xmax = ax.get_xlim()
    ax.set_xlim(xmin, xmax + 3)
    for cont in continents:
        cont_gap = merged[merged['Continent'] == cont]
        last = cont_gap.iloc[-1]
        last_year = int(last['Year'])
        last_gap = last['Gap']
        try:
            line = next(l for l in lines if l.get_label() == cont)
            color = line.get_color()
        except StopIteration:
            color = None
        ax.text(last_year + 1.2, last_gap, cont, color=color, fontsize=9, verticalalignment='center')

    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def main():
    base = os.path.dirname(os.path.dirname(__file__))
    csv_path = os.path.join(base, '数据', '世界各大洲平均寿命.csv')
    out_dir = os.path.join(base, 'outputs')
    os.makedirs(out_dir, exist_ok=True)

    df = load_data(csv_path)

    bar_path = os.path.join(out_dir, 'bar_life_by_continent.png')
    lines_path = os.path.join(out_dir, 'lines_life_by_continent.png')
    gap_path = os.path.join(out_dir, 'gap_life_by_continent.png')

    plot_latest_bar(df, bar_path)
    plot_lines(df, lines_path)
    plot_continent_minus_global(df, gap_path)

    print('Saved:', bar_path)
    print('Saved:', lines_path)
    print('Saved:', gap_path)


if __name__ == '__main__':
    main()
