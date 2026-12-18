import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="ІДЗ — Конструктор графіків", layout="wide")
st.title("Інтерактивний конструктор графіків")
st.markdown("**ІДЗ. Варіант Б.** На основі лабораторної роботи №5.  \n"
            "Мета: дослідити вплив параметрів на графіки математичних функцій.")

# Крок 1. Вибір функцій та обчислювальна модель
functions = ["Синус", "Косинус", "Лінійна", "Квадратична", "Експонента", "Модуль"]


def calculate(name, x, A, k):
    if name == "Синус":
        return A * np.sin(k * x), rf"{A:g}\sin({k:g}x)"
    if name == "Косинус":
        return A * np.cos(k * x), rf"{A:g}\cos({k:g}x)"
    if name == "Лінійна":
        return A * x + k, rf"{A:g}x+{k:g}"
    if name == "Квадратична":
        return A * x**2 + k, rf"{A:g}x^2+{k:g}"
    if name == "Експонента":
        return A * np.exp(k * x), rf"{A:g}e^{{{k:g}x}}"
    return A * np.abs(k * x), rf"{A:g}|{k:g}x|"


with st.expander("Теоретичні відомості"):
    st.latex(r"A\sin(kx),\quad A\cos(kx),\quad Ax+k,\quad Ax^2+k,\quad Ae^{kx},\quad A|kx|")
    st.markdown("Для синуса та косинуса A — амплітуда, k — коефіцієнт частоти, "
                "аргумент задається в радіанах. Для лінійної та квадратичної функцій "
                "k задає вертикальне зміщення. Для експоненти k визначає швидкість зростання, "
                "а для модуля A та k визначають масштаб графіка.")

# Крок 2. Бічна панель керування
st.sidebar.header("Параметри графіків")
a = st.sidebar.number_input("Ліва межа a", -1000.0, 1000.0, -9.0)
b = st.sidebar.number_input("Права межа b", -1000.0, 1000.0, 9.0)
f1 = st.sidebar.selectbox("Перша функція", functions, index=0)
A = st.sidebar.slider("Коефіцієнт A", 0.0, 5.0, 1.0, 0.1)
k = st.sidebar.slider("Коефіцієнт k", 0.1, 5.0, 1.0, 0.1)
color1 = st.sidebar.color_picker("Колір першої функції", "#0000FF")
f2 = st.sidebar.selectbox("Друга функція", functions, index=1)
B = st.sidebar.slider("Коефіцієнт B", 0.0, 5.0, 1.0, 0.1)
m = st.sidebar.slider("Коефіцієнт m", 0.1, 5.0, 1.0, 0.1)
color2 = st.sidebar.color_picker("Колір другої функції", "#FF0000")
n = st.sidebar.slider("Кількість точок", 11, 1001, 91, 10)
show_grid = st.sidebar.checkbox("Показати сітку", value=True)

# Крок 3. Перевірка та обчислення
if not np.isfinite([a, b]).all() or a >= b:
    st.error("Межі мають бути скінченними числами, причому a < b.")
    st.stop()
x = np.linspace(a, b, n)
try:
    with np.errstate(over="raise", invalid="raise"):
        y1, formula1 = calculate(f1, x, A, k)
        y2, formula2 = calculate(f2, x, B, m)
    if not np.isfinite(y1).all() or not np.isfinite(y2).all():
        raise FloatingPointError
except FloatingPointError:
    st.error("Значення функції завеликі. Зменште межі інтервалу або коефіцієнти.")
    st.stop()
st.latex(r"y_1=" + formula1 + r",\qquad y_2=" + formula2)
df = pd.DataFrame({"x": x, "y1": y1, "y2": y2})

# Крок 4. Візуалізація результатів
plot_tab, table_tab = st.tabs(["Графіки", "Таблиця результатів"])
with plot_tab:
    c1, c2, c3 = st.columns(3)
    c1.metric("Кількість точок", n)
    c2.metric("Максимум y1 (у точках)", f"{y1.max():.4g}")
    c3.metric("Максимум y2 (у точках)", f"{y2.max():.4g}")
    fig, ax = plt.subplots(figsize=(9, 3.5))
    ax.plot(x, y1, color=color1, label="$y_1=" + formula1 + "$")
    ax.plot(x, y2, color=color2, label="$y_2=" + formula2 + "$")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("Графіки функцій")
    ax.grid(show_grid)
    ax.legend()
    fig.tight_layout()
    st.pyplot(fig, width=850)
    plt.close(fig)

# Крок 5. Таблиця та експорт
with table_tab:
    st.dataframe(df, hide_index=True)
    st.download_button("Завантажити CSV", df.to_csv(index=False).encode("utf-8-sig"),
                       file_name="results.csv", mime="text/csv")
