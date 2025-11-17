import streamlit as st
import requests
import pandas as pd
import plotly.figure_factory as ff
from datetime import datetime, timedelta
import plotly.express as px
from app.config import WORK_START, WORK_END, WORK_DAYS

API_BASE_URL = "http://localhost:5000"

st.set_page_config(page_title="Планировщик загрузки тестеров", layout="wide")

st.title("📊 Планировщик загрузки тестовых стендов")

tabs = st.tabs(["Создать заказ", "Тестеры", "Заказы", "Расписание", "Отчеты"])

with tabs[0]:
    st.header("Создать новый заказ")
    
    col1, col2 = st.columns(2)
    
    with col1:
        customer = st.text_input("Заказчик", value="ACME Corp")
        model = st.text_input("Модель", value="Pack-X1")
        order_number = st.text_input("Номер заказа", value="")
        cell_type = st.selectbox("Тип ячейки", ["Li-ion", "LFP", "LiPo", "LTO"])
        capacity_Ah = st.number_input("Емкость (Ah)", min_value=0.1, value=3.0, step=0.1)
    
    with col2:
        I_charge = st.number_input("Ток заряда (A)", min_value=0.1, value=1.0, step=0.1)
        charge_voltage = st.number_input("Напряжение заряда (V)", min_value=0.0, value=4.2, step=0.1)
        I_discharge = st.number_input("Ток разряда (A)", min_value=0.1, value=1.0, step=0.1)
        quantity = st.number_input("Количество", min_value=1, value=10, step=1)
        priority = st.number_input("Приоритет (меньше = выше)", min_value=1, value=100, step=1)
    
    if st.button("Создать заказ", type="primary"):
        order_data = {
            "customer": customer,
            "model": model,
            "order_number": order_number,
            "cell_type": cell_type,
            "capacity_Ah": capacity_Ah,
            "I_charge": I_charge,
            "charge_voltage": charge_voltage,
            "I_discharge": I_discharge,
            "quantity": quantity,
            "priority": priority
        }
        
        try:
            response = requests.post(f"{API_BASE_URL}/orders", json=order_data)
            if response.status_code == 200:
                result = response.json()
                st.success(f"✅ Заказ создан! ID: {result['order']['id']}")
                st.json(result['summary'])
            else:
                st.error(f"❌ Ошибка: {response.json().get('detail', 'Unknown error')}")
        except Exception as e:
            st.error(f"❌ Ошибка подключения: {str(e)}")

with tabs[1]:
    st.header("Тестеры")
    
    try:
        response = requests.get(f"{API_BASE_URL}/testers")
        if response.status_code == 200:
            testers = response.json()
            
            df = pd.DataFrame(testers)
            df['free_from_time'] = pd.to_datetime(df['free_from_time'])
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Всего тестеров", len(df))
            with col2:
                active = len(df[df['status'] == 'active'])
                st.metric("Активных", active)
            with col3:
                maintenance = len(df[df['status'] == 'maintenance'])
                st.metric("На обслуживании", maintenance)
            
            st.dataframe(df, use_container_width=True)
        else:
            st.error("Не удалось загрузить тестеры")
    except Exception as e:
        st.error(f"Ошибка подключения: {str(e)}")

with tabs[2]:
    st.header("Заказы")
    
    try:
        response = requests.get(f"{API_BASE_URL}/orders")
        if response.status_code == 200:
            orders = response.json()
            
            if orders:
                # Таблица заказов с кнопками редактирования
                st.subheader("📋 Список заказов")
                
                cols = st.columns([1, 1.5, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1])
                with cols[0]:
                    st.write("**ID**")
                with cols[1]:
                    st.write("**Ном. заказа**")
                with cols[2]:
                    st.write("**Заказчик**")
                with cols[3]:
                    st.write("**Модель**")
                with cols[4]:
                    st.write("**Тип ячейки**")
                with cols[5]:
                    st.write("**Емкость (Ah)**")
                with cols[6]:
                    st.write("**Кол-во**")
                with cols[7]:
                    st.write("**Приоритет**")
                with cols[8]:
                    st.write("**Напряж. заряда (V)**")
                with cols[9]:
                    st.write("**Статус**")
                with cols[10]:
                    st.write("**Дата создания**")
                with cols[11]:
                    st.write("**Действие**")
                
                st.divider()
                
                for order in orders:
                    cols = st.columns([1, 1.5, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1])
                    with cols[0]:
                        st.write(order['id'])
                    with cols[1]:
                        st.write(order.get('order_number', '') or '')
                    with cols[2]:
                        st.write(order['customer'][:20])
                    with cols[3]:
                        st.write(order['model'])
                    with cols[4]:
                        st.write(order['cell_type'])
                    with cols[5]:
                        st.write(f"{order['capacity_Ah']}")
                    with cols[6]:
                        st.write(order['quantity'])
                    with cols[7]:
                        st.write(order['priority'])
                    with cols[8]:
                        st.write(order.get('charge_voltage', '') or '')
                    with cols[9]:
                        st.write(order['status'])
                    with cols[10]:
                        st.write(pd.to_datetime(order['created_at']).strftime('%Y-%m-%d %H:%M'))
                    with cols[11]:
                        if st.button("✏️ Редактировать", key=f"edit_{order['id']}"):
                            st.session_state[f'editing_{order["id"]}'] = True
                    
                    # Если кнопка редактирования нажата — показать форму
                    if st.session_state.get(f'editing_{order["id"]}'):
                        with st.expander(f"Редактировать заказ {order['id']}", expanded=True):
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                new_customer = st.text_input("Заказчик", value=order['customer'], key=f'cust_{order["id"]}')
                                new_model = st.text_input("Модель", value=order['model'], key=f'model_{order["id"]}')
                                new_order_number = st.text_input("Номер заказа", value=order.get('order_number', '') or '', key=f'ordnum_{order["id"]}')
                                new_cell_type = st.selectbox("Тип ячейки", 
                                    ["Li-ion", "LFP", "LiPo", "LTO"], 
                                    index=["Li-ion", "LFP", "LiPo", "LTO"].index(order['cell_type']),
                                    key=f'cell_{order["id"]}')
                                new_capacity = st.number_input("Емкость (Ah)", 
                                    min_value=0.1, value=float(order['capacity_Ah']), 
                                    step=0.1, key=f'cap_{order["id"]}')
                            
                            with col2:
                                new_i_charge = st.number_input("Ток заряда (A)", 
                                    min_value=0.1, value=float(order['I_charge']), 
                                    step=0.1, key=f'icharge_{order["id"]}')
                                new_charge_voltage = st.number_input("Напряжение заряда (V)", min_value=0.0, value=float(order.get('charge_voltage') or 4.2), step=0.1, key=f'cv_{order["id"]}')
                                new_i_discharge = st.number_input("Ток разряда (A)", 
                                    min_value=0.1, value=float(order['I_discharge']), 
                                    step=0.1, key=f'idisch_{order["id"]}')
                                new_quantity = st.number_input("Количество", 
                                    min_value=1, value=int(order['quantity']), 
                                    step=1, key=f'qty_{order["id"]}')
                                new_priority = st.number_input("Приоритет", 
                                    min_value=1, value=int(order['priority']), 
                                    step=1, key=f'prio_{order["id"]}')
                            
                            col_save, col_cancel = st.columns(2)
                            with col_save:
                                if st.button("💾 Сохранить", key=f'save_{order["id"]}', type="primary"):
                                    update_data = {
                                        "customer": new_customer,
                                        "model": new_model,
                                        "order_number": new_order_number,
                                        "cell_type": new_cell_type,
                                        "capacity_Ah": new_capacity,
                                        "I_charge": new_i_charge,
                                        "charge_voltage": new_charge_voltage,
                                        "I_discharge": new_i_discharge,
                                        "quantity": new_quantity,
                                        "priority": new_priority
                                    }
                                    
                                    update_response = requests.put(
                                        f"{API_BASE_URL}/orders/{order['id']}", 
                                        json=update_data
                                    )
                                    
                                    if update_response.status_code == 200:
                                        # Обновление прошло успешно — перепланируем и обновим UI
                                        replan_response = requests.post(f"{API_BASE_URL}/assignments/replan")
                                        if replan_response.status_code == 200:
                                            st.success(f"✅ Заказ {order['id']} обновлен и расписание перепланировано!")
                                            st.session_state[f'editing_{order["id"]}'] = False
                                            # Перезагрузим страницу, чтобы отобразить новые назначения
                                            st.experimental_rerun()
                                        else:
                                            st.warning(f"✅ Заказ {order['id']} обновлен, но перепланирование не удалось: {replan_response.text}")
                                            st.session_state[f'editing_{order["id"]}'] = False
                                    else:
                                        error_msg = update_response.json().get('detail', 'Unknown error')
                                        st.error(f"❌ Ошибка: {error_msg}")
                            
                            with col_cancel:
                                if st.button("❌ Отмена", key=f'cancel_{order["id"]}'):
                                    st.session_state[f'editing_{order["id"]}'] = False
                
                st.divider()
                
                if st.button("Перепланировать все заказы"):
                    replan_response = requests.post(f"{API_BASE_URL}/assignments/replan")
                    if replan_response.status_code == 200:
                        st.success("✅ Перепланирование выполнено!")
                    else:
                        st.error("❌ Ошибка перепланирования")
            else:
                st.info("Нет заказов")
        else:
            st.error("Не удалось загрузить заказы")
    except Exception as e:
        st.error(f"Ошибка подключения: {str(e)}")

with tabs[3]:
    st.header("Расписание (Gantt)")

    try:
        resp_a = requests.get(f"{API_BASE_URL}/assignments")
        resp_t = requests.get(f"{API_BASE_URL}/testers")
        if resp_a.status_code == 200 and resp_t.status_code == 200:
            assignments = resp_a.json()
            testers = resp_t.json()

            if assignments:
                # Определяем общий диапазон дат
                all_dates = []
                for a in assignments:
                    all_dates.append(pd.to_datetime(a['start_time']))
                    all_dates.append(pd.to_datetime(a['end_time']))
                
                global_min_date = min(all_dates).date()
                global_max_date = max(all_dates).date()
                
                # Фильтры по датам
                st.subheader("Фильтры отображения")
                col1, col2, col3 = st.columns([2, 2, 1])
                
                with col1:
                    start_date = st.date_input(
                        "Начало периода", 
                        value=global_min_date,
                        min_value=global_min_date,
                        max_value=global_max_date
                    )
                
                with col2:
                    end_date = st.date_input(
                        "Конец периода", 
                        value=global_max_date,
                        min_value=global_min_date,
                        max_value=global_max_date
                    )
                
                with col3:
                    # Слайдер для сдвига временного окна
                    total_days = (global_max_date - global_min_date).days
                    if total_days > 7:
                        window_days = st.slider(
                            "Размер окна (дни)", 
                            min_value=1, 
                            max_value=total_days,
                            value=min(14, total_days),
                            step=1
                        )
                        
                        # Слайдер для перемещения окна
                        max_offset = max(0, total_days - window_days)
                        if max_offset > 0:
                            offset_days = st.slider(
                                "Сдвиг окна →", 
                                min_value=0, 
                                max_value=max_offset,
                                value=0,
                                step=1
                            )
                            start_date = global_min_date + timedelta(days=offset_days)
                            end_date = start_date + timedelta(days=window_days)
                
                st.divider()
                # Подготовка данных с разбиением по рабочим периодам
                def split_into_work_segments(start_dt, end_dt):
                    segments = []
                    cur = start_dt
                    while cur < end_dt:
                        d = cur.date()
                        # Найти следующий рабочий день, если текущий нерабочий
                        if d.weekday() not in WORK_DAYS:
                            cur = datetime.combine(d + timedelta(days=1), WORK_START)
                            continue

                        work_start = datetime.combine(d, WORK_START)
                        work_end = datetime.combine(d, WORK_END)

                        seg_start = max(cur, work_start)
                        seg_end = min(end_dt, work_end)

                        if seg_start < seg_end:
                            segments.append((seg_start, seg_end))

                        # Перейти к следующему дню
                        cur = datetime.combine(d + timedelta(days=1), WORK_START)

                    return segments

                rows = []
                for a in assignments:
                    start_dt = pd.to_datetime(a['start_time']).to_pydatetime()
                    end_dt = pd.to_datetime(a['end_time']).to_pydatetime()
                    segments = split_into_work_segments(start_dt, end_dt)
                    for seg_start, seg_end in segments:
                        assembly_id = f"O{a['order_id']}_U{a['unit_index']}"  # Уникальный ID для каждой сборки
                        rows.append({
                            'Tester': f"Тестер {a['tester_id']}",
                            'Start': seg_start,
                            'Finish': seg_end,
                            'Assembly': assembly_id,  # Идентификатор сборки для перепланирования
                            'Order': f"Заказ {a['order_id']}",
                            'OrderID': a['order_id'],  # Числовой ID для цвета
                            'unit_index': a['unit_index'],
                            'State': a['state']
                        })

                df = pd.DataFrame(rows)

                if df.empty:
                    st.info("Нет запланированных назначений в рабочее время")
                else:
                    # Список всех тестеров, чтобы строки были по количеству тестеров
                    tester_names = [f"Тестер {t['id']}" for t in testers]

                    # Если каких-то тестеров нет в данных — добавляем невидимые записи, чтобы строка отображалась
                    min_start = df['Start'].min()
                    padding = pd.Timedelta(minutes=1)
                    dummy_rows = []
                    for name in tester_names:
                        if name not in df['Tester'].values:
                            dummy_rows.append({
                                'Tester': name,
                                'Start': min_start,
                                'Finish': min_start + padding,
                                'Order': 'NoTask',
                                'OrderID': None,
                                'unit_index': None,
                                'State': 'idle'
                            })

                    if dummy_rows:
                        df = pd.concat([df, pd.DataFrame(dummy_rows)], ignore_index=True)

                    df['Start'] = pd.to_datetime(df['Start'])
                    df['Finish'] = pd.to_datetime(df['Finish'])
                    
                    # Фильтрация по выбранному диапазону дат
                    start_datetime = pd.Timestamp(datetime.combine(start_date, datetime.min.time()))
                    end_datetime = pd.Timestamp(datetime.combine(end_date, datetime.max.time()))
                    
                    df_filtered = df[
                        (df['Finish'] >= start_datetime) & 
                        (df['Start'] <= end_datetime)
                    ].copy()
                    
                    if df_filtered.empty:
                        st.warning("Нет данных в выбранном диапазоне дат")
                    else:
                        # Цвета: каждый заказ — свой цвет, NoTask — прозрачный
                        unique_orders = sorted(df_filtered['OrderID'].dropna().unique()) if 'OrderID' in df_filtered.columns else []
                        palette = px.colors.qualitative.Plotly
                        # Создаем цветовую карту по OrderID
                        color_discrete_map = {}
                        for i, order_id in enumerate(unique_orders):
                            color_discrete_map[order_id] = palette[i % len(palette)]

                        # Построение timeline БЕЗ группировки по Order (чтобы все на одной линии)
                        fig = px.timeline(
                            df_filtered,
                            x_start='Start',
                            x_end='Finish',
                            y='Tester',
                            color='OrderID',  # Цвет по ID заказа
                            text='Assembly',
                            hover_data=['Order', 'Assembly', 'unit_index', 'State'],
                            category_orders={'Tester': tester_names},
                            color_discrete_map=color_discrete_map
                        )
                        
                        # Обновляем имена в легенде с ID на "Заказ X"
                        def update_legend_name(trace):
                            try:
                                if trace.name and trace.name not in ['None', '', 'nan']:
                                    order_id = int(float(trace.name))
                                    trace.update(name=f"Заказ {order_id}")
                            except (ValueError, TypeError):
                                pass
                        
                        fig.for_each_trace(update_legend_name)

                        # Добавляем визуальные метки для нерабочего времени и выходных
                        current_date = start_datetime.date()
                        end_date_obj = end_datetime.date()
                        
                        shapes = []
                        annotations = []
                        
                        while current_date <= end_date_obj:
                            # Проверяем выходные дни
                            if current_date.weekday() not in WORK_DAYS:  # Сб, Вс
                                day_start = datetime.combine(current_date, datetime.min.time())
                                day_end = datetime.combine(current_date, datetime.max.time())
                                
                                shapes.append(dict(
                                    type="rect",
                                    xref="x",
                                    yref="paper",
                                    x0=day_start,
                                    x1=day_end,
                                    y0=0,
                                    y1=1,
                                    fillcolor="rgba(200, 200, 200, 0.2)",
                                    line_width=0,
                                    layer="below"
                                ))
                                
                                annotations.append(dict(
                                    x=day_start + timedelta(hours=12),
                                    y=1.02,
                                    xref="x",
                                    yref="paper",
                                    text="Выходной",
                                    showarrow=False,
                                    font=dict(size=9, color="gray"),
                                    textangle=-90
                                ))
                            else:
                                # Нерабочие часы в рабочие дни (до 8:00 и после 17:00)
                                # Вечер предыдущего дня до утра текущего
                                night_start = datetime.combine(current_date, datetime.min.time())
                                morning_start = datetime.combine(current_date, WORK_START)
                                
                                if night_start < morning_start:
                                    shapes.append(dict(
                                        type="rect",
                                        xref="x",
                                        yref="paper",
                                        x0=night_start,
                                        x1=morning_start,
                                        y0=0,
                                        y1=1,
                                        fillcolor="rgba(220, 220, 220, 0.15)",
                                        line_width=0,
                                        layer="below"
                                    ))
                                
                                # Вечер текущего дня
                                evening_end = datetime.combine(current_date, WORK_END)
                                night_end = datetime.combine(current_date, datetime.max.time())
                                
                                if evening_end < night_end:
                                    shapes.append(dict(
                                        type="rect",
                                        xref="x",
                                        yref="paper",
                                        x0=evening_end,
                                        x1=night_end,
                                        y0=0,
                                        y1=1,
                                        fillcolor="rgba(220, 220, 220, 0.15)",
                                        line_width=0,
                                        layer="below"
                                    ))
                            
                            current_date += timedelta(days=1)

                        # Увеличиваем высоту баров и уменьшаем отступы
                        fig.update_layout(
                            height=max(1000, len(tester_names) * 20),  # Динамическая высота, 20px на тестер
                            bargap=0.15,  # Отступ между барами (чуть больше для разделения)
                            bargroupgap=0.0,  # Убираем отступ между группами - все на одной линии
                            legend_title_text='Заказ',
                            title='Расписание тестирования',
                            margin=dict(l=120, r=40, t=80, b=40),
                            shapes=shapes,
                            annotations=annotations,
                            xaxis=dict(
                                type='date',
                                range=[start_datetime, end_datetime],
                                rangeslider=dict(visible=True),  # Добавляем нижний слайдер
                                rangeselector=dict(
                                    buttons=list([
                                        dict(count=1, label="1д", step="day", stepmode="backward"),
                                        dict(count=3, label="3д", step="day", stepmode="backward"),
                                        dict(count=7, label="1н", step="day", stepmode="backward"),
                                        dict(count=14, label="2н", step="day", stepmode="backward"),
                                        dict(count=1, label="1м", step="month", stepmode="backward"),
                                        dict(step="all", label="Все")
                                    ])
                                )
                            )
                        )

                        fig.update_yaxes(autorange='reversed', showgrid=True, gridcolor='lightgrey', gridwidth=1)
                        # Настройка отображения баров как прямоугольников с границами
                        fig.update_traces(
                            marker_line_color='white', 
                            marker_line_width=1.5,
                            textposition='inside', 
                            insidetextanchor='middle', 
                            textfont_size=9
                        )
                        fig.update_yaxes(tickfont_size=11)

                        st.plotly_chart(fig, use_container_width=True)

                        st.subheader("Детали назначений")
                        st.dataframe(pd.DataFrame(assignments), use_container_width=True)
            else:
                st.info("Нет запланированных назначений")
        else:
            st.error("Не удалось загрузить расписание или список тестеров")
    except Exception as e:
        st.error(f"Ошибка: {str(e)}")

with tabs[4]:
    st.header("Отчеты")
    
    order_id = st.number_input("ID заказа для экспорта", min_value=1, value=1, step=1)
    
    if st.button("Экспортировать отчет по заказу"):
        try:
            url = f"{API_BASE_URL}/reports/order/{order_id}/csv"
            st.markdown(f"[📥 Скачать CSV отчет]({url})")
        except Exception as e:
            st.error(f"Ошибка: {str(e)}")
    
    st.divider()
    
    col1, col2 = st.columns(2)
    with col1:
        from_date = st.date_input("От даты")
    with col2:
        to_date = st.date_input("До даты")
    
    if st.button("Экспортировать расписание"):
        try:
            url = f"{API_BASE_URL}/reports/schedule/csv?from_date={from_date}&to_date={to_date}"
            st.markdown(f"[📥 Скачать CSV расписание]({url})")
        except Exception as e:
            st.error(f"Ошибка: {str(e)}")

st.sidebar.header("Инициализация")

if st.sidebar.button("Инициализировать БД"):
    try:
        response = requests.post(f"{API_BASE_URL}/init")
        if response.status_code == 200:
            st.sidebar.success("✅ БД инициализирована")
        else:
            st.sidebar.error("❌ Ошибка инициализации")
    except Exception as e:
        st.sidebar.error(f"Ошибка: {str(e)}")

if st.sidebar.button("Загрузить тестовые данные"):
    try:
        response = requests.post(f"{API_BASE_URL}/seed")
        if response.status_code == 200:
            result = response.json()
            st.sidebar.success(f"✅ {result['message']}")
        else:
            st.sidebar.error("❌ Ошибка загрузки данных")
    except Exception as e:
        st.sidebar.error(f"Ошибка: {str(e)}")

st.sidebar.info("API доступен по адресу: http://localhost:3000/docs")
