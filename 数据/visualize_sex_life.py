# 1. 导入需要的库（不变）
import pandas as pd
import matplotlib.pyplot as plt

# 2. 直接在代码里生成数据（彻底不用CSV文件！）
# 这里的“年份”“男性年龄”“女性年龄”就是数据，可直接修改数值
data = {
    "年份": [1960, 1970, 1980, 1990, 2000, 2010, 2020],
    "男性年龄": [50.2, 53.7, 57.1, 60.3, 63.5, 66.8, 69.4],
    "女性年龄": [53.1, 56.8, 60.5, 63.9, 67.2, 70.5, 73.8]
}
# 把数据转换成DataFrame（和读CSV的结果一样）
df = pd.DataFrame(data)

# 3. 确保年份为整数（避免x轴乱序，已处理）
df["年份"] = df["年份"].astype(int)

# 4. 设置中文字体（解决中文乱码，Windows专用）
plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False  # 解决负号显示问题

# 5. 创建图表
plt.figure(figsize=(10, 6))

# 6. 绘制折线图（两条线分别对应男/女寿命）
plt.plot(df["年份"], df["男性年龄"], 
         marker="o",  # 圆形标记
         linestyle="-",  # 实线
         color="#3498db",  # 蓝色
         label="男性平均寿命")

plt.plot(df["年份"], df["女性年龄"], 
         marker="s",  # 正方形标记
         linestyle="-",  # 实线
         color="#e74c3c",  # 红色
         label="女性平均寿命")

# 7. 设置图表细节
plt.xlabel("年份", fontsize=12)
plt.ylabel("平均寿命（岁）", fontsize=12)
plt.title("全球男女平均寿命随时间变化趋势", fontsize=14, fontweight="bold")
plt.xticks(df["年份"], rotation=45)
plt.grid(alpha=0.3)  # 网格线
plt.legend()  # 图例
plt.tight_layout()  # 自动调整布局

# 8. 保存并显示图表
plt.savefig("life_expectancy_trend.png", dpi=300)
plt.show()