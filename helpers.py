# utils/helpers.py - Chart generation and PDF/CSV report utilities

import io, csv, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import base64
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


# ---------------------------------------------------------------------------
# Chart helpers – return base64 PNG strings for embedding in HTML
# ---------------------------------------------------------------------------

def _fig_to_b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight', dpi=100)
    buf.seek(0)
    encoded = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)
    return encoded


def generate_trend_chart(entries):
    """Line chart of study/sleep/screen over last 7 days."""
    if not entries:
        return None
    dates   = [e.date.strftime('%m/%d') for e in entries]
    study   = [e.study_hours for e in entries]
    sleep   = [e.sleep_hours for e in entries]
    screen  = [e.screen_time for e in entries]

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(dates, study,  marker='o', label='Study hrs',  color='#4e73df', linewidth=2)
    ax.plot(dates, sleep,  marker='s', label='Sleep hrs',  color='#1cc88a', linewidth=2)
    ax.plot(dates, screen, marker='^', label='Screen hrs', color='#e74a3b', linewidth=2)
    ax.set_title('Daily Trends (Last 7 Days)', fontsize=13, fontweight='bold')
    ax.set_xlabel('Date'); ax.set_ylabel('Hours')
    ax.legend(); ax.grid(alpha=0.3)
    fig.patch.set_facecolor('#f8f9fc')
    return _fig_to_b64(fig)


def generate_weekly_bar_chart(entries):
    """Grouped bar chart comparing weekly averages."""
    if not entries:
        return None
    metrics = ['Study', 'Sleep', 'Exercise(h)', 'Screen']
    values  = [
        np.mean([e.study_hours for e in entries]),
        np.mean([e.sleep_hours for e in entries]),
        np.mean([e.exercise_minutes / 60 for e in entries]),
        np.mean([e.screen_time for e in entries]),
    ]
    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(metrics, values, color=['#4e73df','#1cc88a','#f6c23e','#e74a3b'], width=0.5)
    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                f'{val:.1f}', ha='center', fontsize=10)
    ax.set_title('Weekly Average Metrics', fontsize=13, fontweight='bold')
    ax.set_ylabel('Hours'); ax.grid(axis='y', alpha=0.3)
    fig.patch.set_facecolor('#f8f9fc')
    return _fig_to_b64(fig)


def generate_heatmap(entries):
    """Heatmap of productivity scores across days."""
    if len(entries) < 3:
        return None
    scores = [e.productivity_score for e in entries]
    dates  = [e.date.strftime('%a %m/%d') for e in entries]
    data   = np.array(scores).reshape(1, -1)

    fig, ax = plt.subplots(figsize=(max(6, len(entries)), 2))
    sns.heatmap(data, annot=True, fmt='.0f', cmap='RdYlGn',
                xticklabels=dates, yticklabels=['Score'],
                vmin=0, vmax=100, ax=ax, linewidths=0.5)
    ax.set_title('Productivity Score Heatmap', fontsize=13, fontweight='bold')
    fig.patch.set_facecolor('#f8f9fc')
    return _fig_to_b64(fig)


def generate_burnout_gauge(risk_pct):
    """Semicircular gauge for burnout risk."""
    fig, ax = plt.subplots(figsize=(5, 3), subplot_kw={'projection': 'polar'})
    theta = np.linspace(0, np.pi, 200)
    # Background arc
    ax.plot(theta, [1]*200, color='#e0e0e0', linewidth=20, solid_capstyle='round')
    # Risk arc
    risk_theta = np.linspace(0, np.pi * risk_pct / 100, 200)
    color = '#1cc88a' if risk_pct < 40 else ('#f6c23e' if risk_pct < 70 else '#e74a3b')
    ax.plot(risk_theta, [1]*200, color=color, linewidth=20, solid_capstyle='round')
    ax.set_ylim(0, 1.5); ax.set_theta_zero_location('W'); ax.set_theta_direction(-1)
    ax.axis('off')
    ax.text(np.pi/2, 0.1, f'{risk_pct}%', ha='center', va='center',
            fontsize=22, fontweight='bold', color=color)
    ax.text(np.pi/2, -0.3, 'Burnout Risk', ha='center', fontsize=11, color='#555')
    fig.patch.set_facecolor('#f8f9fc')
    return _fig_to_b64(fig)


# ---------------------------------------------------------------------------
# Report generation
# ---------------------------------------------------------------------------

def generate_csv_report(entries, eco_entries):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Date','Study hrs','Sleep hrs','Exercise min','Screen hrs',
                     'Stress','Mood','Burnout Risk %','Productivity Score'])
    for e in entries:
        writer.writerow([e.date, e.study_hours, e.sleep_hours, e.exercise_minutes,
                         e.screen_time, e.stress_level, e.mood,
                         e.burnout_risk, e.productivity_score])
    writer.writerow([])
    writer.writerow(['Date','Electricity kWh','Water L','Plastic items','Eco Score'])
    for e in eco_entries:
        writer.writerow([e.date, e.electricity_kwh, e.water_litres, e.plastic_items, e.eco_score])
    output.seek(0)
    return output.getvalue()


def generate_pdf_report(user, entries, eco_entries):
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4)
    styles = getSampleStyleSheet()
    story  = []

    story.append(Paragraph(f'LifeSync AI – Weekly Report for {user.name}', styles['Title']))
    story.append(Spacer(1, 12))

    # Wellness table
    story.append(Paragraph('Wellness Entries', styles['Heading2']))
    data = [['Date','Study','Sleep','Exercise','Screen','Burnout%','Productivity']]
    for e in entries:
        data.append([str(e.date), e.study_hours, e.sleep_hours,
                     e.exercise_minutes, e.screen_time,
                     e.burnout_risk, e.productivity_score])
    t = Table(data, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#4e73df')),
        ('TEXTCOLOR',  (0,0), (-1,0), colors.white),
        ('FONTSIZE',   (0,0), (-1,-1), 9),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f2f2f2')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
    ]))
    story.append(t); story.append(Spacer(1, 16))

    # Eco table
    story.append(Paragraph('Eco Impact Entries', styles['Heading2']))
    eco_data = [['Date','Electricity kWh','Water L','Plastic items','Eco Score']]
    for e in eco_entries:
        eco_data.append([str(e.date), e.electricity_kwh, e.water_litres, e.plastic_items, e.eco_score])
    t2 = Table(eco_data, repeatRows=1)
    t2.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1cc88a')),
        ('TEXTCOLOR',  (0,0), (-1,0), colors.white),
        ('FONTSIZE',   (0,0), (-1,-1), 9),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f2f2f2')]),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
    ]))
    story.append(t2)
    doc.build(story)
    buf.seek(0)
    return buf
