import pandas as pd
import plotly.express as px
import chardet
import warnings

# 忽略无关警告，不影响运行
warnings.simplefilter(action='ignore', category=FutureWarning)

# ----------------------
# 1. 读取CSV数据（GDP+寿命）——用相对路径（和代码同目录）
# ----------------------
# 自动检测CSV文件编码（解决中文乱码）
with open('202 年不同 GDP 国家人均寿命_处理后.csv', 'rb') as f:  # 直接写文件名
    encoding = chardet.detect(f.read())['encoding']

# 读取CSV
csv_data = pd.read_csv(
    '202 年不同 GDP 国家人均寿命_处理后.csv',  # 同上，直接写文件名
    encoding=encoding
)

# ----------------------
# 2. 读取Excel数据（健康支出）——同样用相对路径
# ----------------------
excel_file = pd.ExcelFile('2023年不同健康卫生支出的国家人均寿命.xlsx')  # 直接写文件名
health_data = excel_file.parse('life-expectancy-vs-healthcare-e')  # 工作表名不变

# ----------------------
# 3. 合并数据（按国家匹配，只保留两边都有的国家）
# ----------------------
merged_df = pd.merge(
    csv_data, 
    health_data, 
    on='国家', 
    how='inner'  # 确保数据完整，避免空值
)

# ----------------------
# 4. 绘制气泡图
# ----------------------
fig = px.scatter(
    merged_df,
    x='GDP per capita',          # X轴：人均GDP
    y='寿命（岁）',               # Y轴：人均寿命（来自Excel）
    size='当前健康卫生支出, PPP (current international $)',  # 气泡大小=健康支出
    color='大洲_x',               # 颜色=大洲（来自CSV的大洲列）
    hover_name='国家',            # 鼠标悬停显示国家名
    size_max=60,                 # 最大气泡尺寸（避免过大遮挡）
    title='2023年不同大洲国家GDP、健康支出与人均寿命关系',
    labels={                     # 自定义坐标轴标签，更易读
        'GDP per capita': '人均GDP（美元）',
        '寿命（岁）': '人均寿命（岁）',
        '当前健康卫生支出, PPP (current international $)': '人均健康支出（美元）',
        '大洲_x': '所属大洲'
    },
    color_discrete_sequence=px.colors.qualitative.D3  # 美观的大洲配色
)

# 显示图表（VS Code会自动打开浏览器预览，或在输出面板点击链接）
fig.show()
import pandas as pd
import plotly.express as px
import chardet
import warnings

warnings.simplefilter(action='ignore', category=FutureWarning)

# 1. 读取数据（和之前一致，确保路径正确）
with open('202 年不同 GDP 国家人均寿命_处理后.csv', 'rb') as f:
    encoding = chardet.detect(f.read())['encoding']
csv_data = pd.read_csv('202 年不同 GDP 国家人均寿命_处理后.csv', encoding=encoding)
health_data = pd.ExcelFile('2023年不同健康卫生支出的国家人均寿命.xlsx').parse('life-expectancy-vs-healthcare-e')
merged_df = pd.merge(csv_data, health_data, on='国家', how='inner')

# 2. 绘制气泡图（和之前一致）
fig = px.scatter(
    merged_df,
    x='GDP per capita',
    y='寿命（岁）',
    size='当前健康卫生支出, PPP (current international $)',
    color='大洲_x',
    hover_name='国家',
    size_max=60,
    title='2023年不同大洲国家GDP、健康支出与人均寿命关系',
    labels={
        'GDP per capita': '人均GDP（美元）',
        '寿命（岁）': '人均寿命（岁）',
        '当前健康卫生支出, PPP (current international $)': '人均健康支出（美元）',
        '大洲_x': '所属大洲'
    },
    color_discrete_sequence=px.colors.qualitative.D3
)

# 3. 自动保存为HTML（关键新增代码）
fig.write_html(
    '国家GDP健康寿命气泡图.html',  # 保存的文件名，会存在代码同目录下
    auto_open=True  # 保存后自动在浏览器打开（可选，设为False则不自动打开）
)

# 可选：同时保留原有的显示逻辑
fig.show()