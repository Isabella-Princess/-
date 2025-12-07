# -*- coding: utf-8 -*-
"""
Visualize global average life expectancy over time.

Generates:
- outputs/global_life_line.png        (time series with annotations)
- outputs/global_yearly_change.png   (yearly diff bar chart)
- outputs/global_rolling_avg.png     (rolling 5-year average)

Usage:
    python scripts/visualize_global_life.py
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


def load_data(csv_path):
    # Try common encodings to handle files saved in various encodings
    encodings = ['utf-8', 'utf-8-sig', 'gb18030', 'gbk', 'latin1']
    last_exc = None
    for enc in encodings:
        try:
            df = pd.read_csv(csv_path, encoding=enc)
            break
        except Exception as e:
            last_exc = e
    else:
        # re-raise the last exception
        raise last_exc
    # rename year column if needed
    if '时间（年）' in df.columns:
        df = df.rename(columns={'时间（年）': 'Year'})
    # possible Chinese header for life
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


def plot_time_series(df, out_path):
    plt.figure(figsize=(10, 5))
    sns.set_style('whitegrid')
    ax = sns.lineplot(data=df, x='Year', y='Life', marker='o')
    ax.set_title('Global Average Life Expectancy Over Time')
    ax.set_ylabel('Life Expectancy (years)')

    # highlight decades
    ax.axvspan(1990, 1999, color='grey', alpha=0.12)
    ax.text(1994.5, ax.get_ylim()[1] - 1.5, '1990s', ha='center')
    ax.axvspan(2000, 2009, color='grey', alpha=0.08)
    ax.text(2004.5, ax.get_ylim()[1] - 1.5, '2000s', ha='center')

    # mark 2020
    ax.axvline(2020, color='red', linestyle='--', linewidth=1)
    ax.text(2020 + 0.2, ax.get_ylim()[0] + 1, '2020 (COVID-19)', color='red')

    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_yearly_change(df, out_path):
    df2 = df.copy()
    df2['Diff'] = df2['Life'].diff()
    plt.figure(figsize=(10, 4))
    sns.set_style('whitegrid')
    ax = sns.barplot(data=df2.dropna(), x='Year', y='Diff', color='#4c72b0')
    ax.set_title('Yearly Change in Global Life Expectancy')
    ax.set_ylabel('Change (years)')
    # rotate xticks to avoid crowd
    ax.set_xticklabels(ax.get_xticklabels(), rotation=60)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def plot_rolling_average(df, out_path, window=5):
    df2 = df.copy()
    df2['Rolling'] = df2['Life'].rolling(window=window, center=True, min_periods=1).mean()
    plt.figure(figsize=(10, 5))
    sns.set_style('whitegrid')
    ax = sns.lineplot(data=df2, x='Year', y='Life', label='Yearly', marker='o', alpha=0.4)
    sns.lineplot(data=df2, x='Year', y='Rolling', label=f'{window}-yr Rolling Avg', color='orange')
    ax.set_title(f'Global Life Expectancy and {window}-Year Rolling Average')
    ax.set_ylabel('Life Expectancy (years)')
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def main():
    base = os.path.dirname(os.path.dirname(__file__))
    csv_path = os.path.join(base, '数据', '全球平均寿命变化.csv')
    out_dir = os.path.join(base, 'outputs')
    os.makedirs(out_dir, exist_ok=True)

    df = load_data(csv_path)

    p1 = os.path.join(out_dir, 'global_life_line.png')
    p2 = os.path.join(out_dir, 'global_yearly_change.png')
    p3 = os.path.join(out_dir, 'global_rolling_avg.png')

    plot_time_series(df, p1)
    plot_yearly_change(df, p2)
    plot_rolling_average(df, p3)

    print('Saved:', p1)
    print('Saved:', p2)
    print('Saved:', p3)


if __name__ == '__main__':
    main()
