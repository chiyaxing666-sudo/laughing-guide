
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False


df = pd.read_excel('/Users/duoduo/Desktop/carbon_emission.xlsx', sheet_name='carbon_emission')

print("数据形状:", df.shape)
print("\n列名:")
print(df.columns.tolist())
print("\n数据类型:")
print(df.dtypes)
print("\n前10行数据:")
print(df.head(10))



print("上游碳排放占比（upstream_percent_total_pcf）的唯一值数量:", df['upstream_percent_total_pcf'].nunique())
print("\n下游碳排放占比（downstream_percent_total_pcf）的唯一值数量:", df['downstream_percent_total_pcf'].nunique())
print("\n运营碳排放占比（operations_percent_total_pcf）的唯一值数量:", df['operations_percent_total_pcf'].nunique())


upstream_na = df[df['upstream_percent_total_pcf'].astype(str).str.contains('N/a', case=False, na=False)]
print(f"\n包含'N/a'的上游数据行数: {len(upstream_na)}")
print(f"总数据行数: {len(df)}")
print(f"有效数据行数: {len(df) - len(upstream_na)}")


df_clean = df[~df['upstream_percent_total_pcf'].astype(str).str.contains('N/a', case=False, na=False)].copy()

df_clean['upstream_percent'] = pd.to_numeric(df_clean['upstream_percent_total_pcf'], errors='coerce')
df_clean['operations_percent'] = pd.to_numeric(df_clean['operations_percent_total_pcf'], errors='coerce')
df_clean['downstream_percent'] = pd.to_numeric(df_clean['downstream_percent_total_pcf'], errors='coerce')

print(f"清洗后数据行数: {len(df_clean)}")
print(f"\n数据类型:")
print(df_clean[['upstream_percent', 'operations_percent', 'downstream_percent']].dtypes)


print("\n各行业样本数量:")
industry_counts = df_clean['industry_group'].value_counts()
print(industry_counts)


industry_stats = df_clean.groupby('industry_group').agg({
    'upstream_percent': ['mean', 'median', 'std', 'count'],
    'operations_percent': ['mean', 'median', 'std'],
    'downstream_percent': ['mean', 'median', 'std']
}).round(2)

print("各行业上下游碳排放分布统计:")
print(industry_stats.to_string())


heatmap_data = df_clean.groupby('industry_group').agg({
    'upstream_percent': 'mean',
    'operations_percent': 'mean',
    'downstream_percent': 'mean'
}).round(2)


heatmap_data.columns = ['上游', '运营', '下游']

industry_counts = df_clean['industry_group'].value_counts()
valid_industries = industry_counts[industry_counts >= 5].index.tolist()
heatmap_data_filtered = heatmap_data.loc[valid_industries]


fig, ax = plt.subplots(figsize=(12, 10))
sns.heatmap(heatmap_data_filtered, annot=True, fmt='.2f', cmap='RdYlGn_r', 
            linewidths=0.5, cbar_kws={'label': '碳排放占比'}, ax=ax)
ax.set_title('各行业上中下游碳排放占比热力图', fontsize=16, fontweight='bold', pad=20)
ax.set_xlabel('碳排放阶段', fontsize=12)
ax.set_ylabel('行业', fontsize=12)
plt.tight_layout()

plt.show()


