import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False

# 1. CSV 데이터 로드 (스크립트와 같은 폴더에 위치해야 함)
df_grid = pd.read_csv('grid_HxLID.csv')
df_src = pd.read_csv('heat_source_placement.csv')

# 2. 기하 및 물성 상수 (SI 단위: m, W, K, W/m^2K)
a, b = 75.0e-3, 75.0e-3          # Lid X, Y 크기 [m]
A_lid = a * b                    # 5.625e-3 m^2 (5625 mm^2)
k_lid = 400.0                    # Cu 열전도도 [W/mK]
k_tim1 = 8.0                     # TIM1 열전도도 [W/mK]
T_amb = 45.0                     # 냉각수 기준 온도 [degC]
Q_total = df_src['power_W'].sum()  # 총 발열량 1068 W

# 2D 푸리에 급수 고유파수 (M=N=150 모드)
M_modes, N_modes = 150, 150
m_idx = np.arange(1, M_modes + 1)
n_idx = np.arange(1, N_modes + 1)
lam = m_idx * np.pi / a
del_n = n_idx * np.pi / b
LAM, DEL = np.meshgrid(lam, del_n, indexing='ij')
GAM = np.sqrt(LAM**2 + DEL**2)

def phi_func(gamma, t, h_eff, k):
    """Muzychka-Culham-Yovanovich (2003) Eq. 14 확산 함수"""
    Bi_g = h_eff / (k * gamma)
    th = np.tanh(gamma * t)
    return (1.0 + Bi_g * th) / (th + Bi_g)

def compute_fourier_coeffs(t_m, h_eff):
    Cx = np.zeros(M_modes)
    Cy = np.zeros(N_modes)
    Cxy = np.zeros((M_modes, N_modes))

    phi_x = phi_func(lam, t_m, h_eff, k_lid)
    phi_y = phi_func(del_n, t_m, h_eff, k_lid)
    phi_xy = phi_func(GAM, t_m, h_eff, k_lid)

    for _, row in df_src.iterrows():
        xc, yc = row['x_c_mm'] * 1e-3, row['y_c_mm'] * 1e-3
        c, d = row['w_mm'] * 1e-3, row['h_mm'] * 1e-3
        Q = row['power_W']
        sx = np.cos(lam * xc) * np.sin(lam * c / 2.0)
        sy = np.cos(del_n * yc) * np.sin(del_n * d / 2.0)
        Cx += (4.0 * Q / (a * b * c * k_lid * lam**2)) * sx * phi_x
        Cy += (4.0 * Q / (a * b * d * k_lid * del_n**2)) * sy * phi_y
        Cxy += (16.0 * Q / (a * b * c * d * k_lid * LAM * DEL * GAM)) * np.outer(sx, sy) * phi_xy

    return Cx, Cy, Cxy

def solve_mcy_3d(t_mm, h_top, blt2_mm=0.0, k_tim2=5.2, n_grid=21):
    """다중 직사각형 열원 3D 확산·수축 직렬 열저항망 계산"""
    t_m = t_mm * 1e-3
    blt2_m = blt2_mm * 1e-3

    R_tim2 = blt2_m / (k_tim2 * A_lid)
    R_conv = 1.0 / (h_top * A_lid)
    h_eff = 1.0 / ((R_tim2 + R_conv) * A_lid)
    R_1D_lid = t_m / (k_lid * A_lid)

    Cx, Cy, Cxy = compute_fourier_coeffs(t_m, h_eff)

    out = {}
    for _, srow in df_src.iterrows():
        name = srow['source']
        xc, yc = srow['x_c_mm'] * 1e-3, srow['y_c_mm'] * 1e-3
        c, d = srow['w_mm'] * 1e-3, srow['h_mm'] * 1e-3
        A_s = c * d
        Q_s = srow['power_W']
        blt1 = srow['tim1_BLT_mm'] * 1e-3

        R_tim1 = blt1 / (k_tim1 * A_s)
        R_ped = (0.20e-3 / (k_lid * A_s)) if srow['zone'] == 'GPU' else 0.0

        xg = np.linspace(xc - c / 2.0, xc + c / 2.0, n_grid)
        yg = np.linspace(yc - d / 2.0, yc + d / 2.0, n_grid)
        cos_mx = np.cos(np.outer(lam, xg))
        cos_ny = np.cos(np.outer(del_n, yg))
        field = (Cx @ cos_mx)[:, None] + (Cy @ cos_ny)[None, :] + (cos_mx.T @ Cxy @ cos_ny)
        theta_spread_pk = np.max(field)

        R_spread_eff = theta_spread_pk / Q_s
        T_j = T_amb + Q_total * (R_conv + R_tim2 + R_1D_lid) + theta_spread_pk + Q_s * (R_tim1 + R_ped)
        w_s = Q_s / Q_total

        out[name] = {
            'T_j': T_j,
            'R_tim1_ped': R_tim1 + R_ped,
            'R_spread_eff': R_spread_eff,
            'R_1D_lid': R_1D_lid,
            'R_tim2': R_tim2,
            'R_conv': R_conv,
            'wR_tim1': w_s * (R_tim1 + R_ped),
            'wR_spread': w_s * R_spread_eff,
            'R_jc_sys': (T_j - T_amb) / Q_total,
            'R_jc_app': (T_j - T_amb) / Q_s,
        }
    return out

# 3. 42셀 전체 검증 및 CSV 저장
rows_42 = []
for _, row in df_grid.iterrows():
    h = row['H_TOP']
    t = row['T_LID_mm']
    res = solve_mcy_3d(t, h, blt2_mm=0.0)
    g = res['GPU1']
    hot_hbm = max([f'HBM{i}' for i in range(1, 9)], key=lambda k: res[k]['T_j'])
    hb = res[hot_hbm]

    rows_42.append({
        'H_TOP': h,
        'T_LID_mm': t,
        'sim_GPU_C': row['GPU_peak_C'],
        'mod_GPU_C': g['T_j'],
        'diff_GPU_C': g['T_j'] - row['GPU_peak_C'],
        'sim_HBM_C': row['HBM_peak_C'],
        'mod_HBM_C': hb['T_j'],
        'diff_HBM_C': hb['T_j'] - row['HBM_peak_C'],
        'GPU_R_jc_sys_mKW': g['R_jc_sys'] * 1e3,
        'GPU_wR_spread_mKW': g['wR_spread'] * 1e3,
        'R_1D_lid_mKW': g['R_1D_lid'] * 1e3,
        'R_conv_mKW': g['R_conv'] * 1e3,
        'GPU_wR_tim1_mKW': g['wR_tim1'] * 1e3,
    })

df_out = pd.DataFrame(rows_42)
df_out.to_csv('resistance_decomposition_42cells.csv', index=False, encoding='utf-8-sig')
print("[완료] 42셀 검증 수치표 저장 -> resistance_decomposition_42cells.csv")
print(df_out[['H_TOP', 'T_LID_mm', 'sim_GPU_C', 'mod_GPU_C', 'GPU_R_jc_sys_mKW', 'GPU_wR_spread_mKW', 'R_1D_lid_mKW']].to_string(index=False, float_format=lambda x: f"{x:.2f}"))

# 4. 그래프 생성 (fig_a, fig_b, fig_c)
t_dense = np.linspace(0.5, 16.0, 80)
h_vals = [1000, 5000, 10000, 15000, 30000, 50000]
dense_records = []
for h in h_vals:
    for t in t_dense:
        r = solve_mcy_3d(t, h, blt2_mm=0.0)
        g, hb = r['GPU1'], r['HBM2']
        dense_records.append({
            'H_TOP': h, 't_mm': t, 'GPU_T': g['T_j'], 'HBM_T': hb['T_j'],
            'GPU_wR_tim1': g['wR_tim1'], 'GPU_wR_spread': g['wR_spread'],
            'R_1D_lid': g['R_1D_lid'], 'R_conv': g['R_conv'], 'GPU_R_jc_sys': g['R_jc_sys'],
        })
df_dense = pd.DataFrame(dense_records)

# Figure (a): 저항 성분 분해
fig, axes = plt.subplots(1, 3, figsize=(16, 5.2), dpi=160)
sub5k = df_dense[df_dense['H_TOP'] == 5000]
axes[0].plot(sub5k['t_mm'], sub5k['GPU_R_jc_sys']*1e3, 'k-', lw=2.5, label='Total R_jc,sys')
axes[0].plot(sub5k['t_mm'], sub5k['GPU_wR_spread']*1e3, 'r--', lw=2.0, label='Spreading (down)')
axes[0].plot(sub5k['t_mm'], sub5k['R_1D_lid']*1e3, 'b-.', lw=2.0, label='1D Lid Cond (up)')
axes[0].plot(sub5k['t_mm'], sub5k['R_conv']*1e3, 'g:', lw=1.8, label='Convection (const)')
axes[0].plot(sub5k['t_mm'], sub5k['GPU_wR_tim1']*1e3, 'm:', lw=1.8, label='TIM1+Ped (const)')
axes[0].set_title('(a1) GPU R_jc,sys Decomposition (H=5000)', fontweight='bold')
axes[0].set_xlabel('Lid Thickness t [mm]')
axes[0].set_ylabel('Resistance [mK/W]')
axes[0].grid(True, alpha=0.3)
axes[0].legend(fontsize=8)

for h in [5000, 10000, 15000, 30000, 50000]:
    sub = df_dense[df_dense['H_TOP'] == h]
    axes[1].plot(sub['t_mm'], sub['GPU_R_jc_sys']*1e3, lw=2.0, label=f'H_TOP={h:,}')
axes[1].set_title('(a2) Total R_jc,sys Across H_TOP (DLC)', fontweight='bold')
axes[1].set_xlabel('Lid Thickness t [mm]')
axes[1].set_ylabel('Total R_jc,sys [mK/W]')
axes[1].grid(True, alpha=0.3)
axes[1].legend(fontsize=8.5)

tim2_rows = []
for t in t_dense:
    r2 = solve_mcy_3d(t, 30000, blt2_mm=0.10, k_tim2=5.2)['GPU1']
    tim2_rows.append({'t_mm': t, 'R_jc_sys': r2['R_jc_sys'], 'wR_spread': r2['wR_spread'],
                      'R_1D_lid': r2['R_1D_lid'], 'R_tim2': r2['R_tim2'], 'const': r2['R_conv']+r2['wR_tim1']})
df_t2 = pd.DataFrame(tim2_rows)
axes[2].plot(df_t2['t_mm'], df_t2['R_jc_sys']*1e3, 'k-', lw=2.5, label='Total R_jc,sys (w/ TIM2)')
axes[2].plot(df_t2['t_mm'], df_t2['wR_spread']*1e3, 'r--', lw=2.0, label='Spreading (down)')
axes[2].plot(df_t2['t_mm'], df_t2['R_1D_lid']*1e3, 'b-.', lw=2.0, label='1D Lid Cond (up)')
axes[2].plot(df_t2['t_mm'], df_t2['R_tim2']*1e3, 'c:', lw=2.0, label='TIM2 (0.1mm, k=5.2)')
axes[2].plot(df_t2['t_mm'], df_t2['const']*1e3, 'g:', lw=1.8, label='R_conv + wR_TIM1')
axes[2].set_title('(a3) Full Stack w/ TIM2 (H=30000, BLT2=0.1mm)', fontweight='bold')
axes[2].set_xlabel('Lid Thickness t [mm]')
axes[2].set_ylabel('Resistance [mK/W]')
axes[2].grid(True, alpha=0.3)
axes[2].legend(fontsize=8)
plt.tight_layout()
plt.savefig('fig_a_resistance_decomposition.png', dpi=160)

# Figure (b): 모델 vs 시뮬레이션 Tmax 오버레이
fig, axes = plt.subplots(2, 3, figsize=(15.5, 9.0), dpi=160)
for idx, h in enumerate(h_vals):
    ax = axes.flatten()[idx]
    sub_mod = df_dense[df_dense['H_TOP'] == h]
    sub_sim = df_grid[df_grid['H_TOP'] == h].sort_values('T_LID_mm')
    ax.plot(sub_sim['T_LID_mm'], sub_sim['GPU_peak_C'], 'ro-', lw=2.0, label='Sim GPU_peak')
    ax.plot(sub_sim['T_LID_mm'], sub_sim['HBM_peak_C'], 'bs-', lw=2.0, label='Sim HBM_peak')
    ax.plot(sub_mod['t_mm'], sub_mod['GPU_T'], 'r--', lw=1.8, label='Model GPU (top)')
    ax.plot(sub_mod['t_mm'], sub_mod['HBM_T'], 'b--', lw=1.8, label='Model HBM (top)')
    ax.set_title(f'H_TOP = {h:,} W/m2K', fontweight='bold')
    ax.set_xlabel('Lid Thickness t [mm]')
    ax.set_ylabel('Peak Temp [degC]')
    ax.grid(True, alpha=0.3)
    if idx == 0:
        ax.legend(fontsize=8)
plt.tight_layout()
plt.savefig('fig_b_tmax_overlay.png', dpi=160)
print("[완료] 검증 그래프 저장 -> fig_a_resistance_decomposition.png, fig_b_tmax_overlay.png")

# 5. (선택) Plotly가 설치되어 있으면 3D 열원 배치 + Lid 하면 확산 온도장 HTML 뷰어 생성
try:
    import plotly.graph_objects as go
    Cx, Cy, Cxy = compute_fourier_coeffs(4.0e-3, 5000.0)
    xg = np.linspace(0, a, 80)
    yg = np.linspace(0, b, 80)
    cos_mx = np.cos(np.outer(lam, xg))
    cos_ny = np.cos(np.outer(del_n, yg))
    T_map = T_amb + Q_total * (1.0/(5000*A_lid) + 4.0e-3/(k_lid*A_lid)) + (
        (Cx @ cos_mx)[:, None] + (Cy @ cos_ny)[None, :] + (cos_mx.T @ Cxy @ cos_ny)
    )
    fig3d = go.Figure(data=[go.Surface(x=xg*1e3, y=yg*1e3, z=T_map, colorscale='Inferno', colorbar_title='Temp [C]')])
    fig3d.update_layout(
        title='3D Lid Bottom Spreading Temperature Map (H_TOP=5000, t=4mm)',
        scene=dict(xaxis_title='X [mm]', yaxis_title='Y [mm]', zaxis_title='Lid Bottom T [C]')
    )
    fig3d.write_html('verify_3d_spreading.html', auto_open=False)
    print("[완료] 3D 인터랙티브 뷰어 저장 -> verify_3d_spreading.html (더블클릭해서 브라우저로 열기)")
except ImportError:
    print("[안내] plotly 미설치로 3D HTML 뷰어는 건너뛰었습니다. (pip install plotly 후 재실행 가능)")