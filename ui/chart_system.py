#!/usr/bin/env python3
"""
?ㅼ떆媛?李⑦듃 ?쒖뒪??
Real-time Chart System with Technical Indicators
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.subplots as sp
import pandas as pd
import numpy as np
import requests
import json
import time


# Helper: safely coerce a value to int or float for Streamlit numeric widgets
def _coerce_number(value, default=None, to_type=float):
    if value is None:
        return default
    try:
        if isinstance(value, dict) and 'value' in value:
            value = value['value']
        if isinstance(value, (int, float)):
            return to_type(value)
        if isinstance(value, str):
            v = value.replace(',', '')
            return to_type(float(v))
        return to_type(value)
    except Exception:
        return default
from datetime import datetime, timedelta
import asyncio
from typing import Dict, List, Optional

class RealTimeChart:
    def __init__(self):
        self.api_base = "http://localhost:8003"
        self.data_cache = {}
        self.last_update = None
        
    def fetch_market_data(self, symbol: str = "BTC-USDT", timeframe: str = "1m", limit: int = 100):
        """?쒖옣 ?곗씠??媛?몄삤湲?(紐⑥쓽 ?곗씠??"""
        try:
            # ?ㅼ젣 ?섍꼍?먯꽌??OKX API ?몄텧
            # ?꾩옱??紐⑥쓽 ?곗씠???앹꽦
            end_time = datetime.now()
            start_time = end_time - timedelta(hours=limit/60)
            
            # ?쒓컙 媛꾧꺽 ?앹꽦
            time_range = pd.date_range(start=start_time, end=end_time, periods=limit)
            
            # 媛?곸쓽 媛寃??곗씠???앹꽦 (BTC 湲곗?)
            np.random.seed(42)
            base_price = 65000
            prices = []
            current_price = base_price
            
            for i in range(limit):
                # ?쒕뜡 ?뚰겕 + ?몃젋??
                change = np.random.normal(0, 0.01) + 0.0002  # ?쎄컙???곸듅 ?명뼢
                current_price = current_price * (1 + change)
                prices.append(current_price)
            
            # OHLCV ?곗씠???앹꽦
            ohlcv_data = []
            for i, (timestamp, price) in enumerate(zip(time_range, prices)):
                if i == 0:
                    open_price = price
                else:
                    open_price = prices[i-1]
                
                high = max(open_price, price) * (1 + np.random.uniform(0, 0.005))
                low = min(open_price, price) * (1 - np.random.uniform(0, 0.005))
                volume = np.random.uniform(10, 100)
                
                ohlcv_data.append({
                    'timestamp': timestamp,
                    'open': open_price,
                    'high': high,
                    'low': low,
                    'close': price,
                    'volume': volume
                })
            
            df = pd.DataFrame(ohlcv_data)
            self.data_cache[symbol] = df
            self.last_update = datetime.now()
            
            return df
            
        except Exception as e:
            st.error(f"?곗씠??媛?몄삤湲??ㅽ뙣: {e}")
            return pd.DataFrame()
    
    def calculate_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """湲곗닠吏??怨꾩궛"""
        if df.empty:
            return df
            
        df = df.copy()
        
        # ?대룞?됯퇏??
        df['EMA_20'] = df['close'].ewm(span=20).mean()
        df['EMA_50'] = df['close'].ewm(span=50).mean()
        df['SMA_20'] = df['close'].rolling(window=20).mean()
        
        # RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        
        # MACD
        exp1 = df['close'].ewm(span=12).mean()
        exp2 = df['close'].ewm(span=26).mean()
        df['MACD'] = exp1 - exp2
        df['MACD_signal'] = df['MACD'].ewm(span=9).mean()
        df['MACD_histogram'] = df['MACD'] - df['MACD_signal']
        
        # 蹂쇰┛? 諛대뱶
        df['BB_middle'] = df['close'].rolling(window=20).mean()
        bb_std = df['close'].rolling(window=20).std()
        df['BB_upper'] = df['BB_middle'] + (bb_std * 2)
        df['BB_lower'] = df['BB_middle'] - (bb_std * 2)
        
        return df
    
    def get_trading_signals(self, df: pd.DataFrame) -> Dict:
        """?몃젅?대뵫 ?좏샇 ?앹꽦"""
        if df.empty or len(df) < 50:
            return {'signals': [], 'current_signal': 'HOLD'}
        
        signals = []
        current_signal = 'HOLD'
        
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        
        # EMA ?щ줈?ㅼ삤踰??좏샇
        if latest['EMA_20'] > latest['EMA_50'] and prev['EMA_20'] <= prev['EMA_50']:
            signals.append({
                'type': 'BUY',
                'reason': 'EMA 怨⑤뱺 ?щ줈??,
                'timestamp': latest['timestamp'],
                'price': latest['close']
            })
            current_signal = 'BUY'
        elif latest['EMA_20'] < latest['EMA_50'] and prev['EMA_20'] >= prev['EMA_50']:
            signals.append({
                'type': 'SELL', 
                'reason': 'EMA ?곕뱶 ?щ줈??,
                'timestamp': latest['timestamp'],
                'price': latest['close']
            })
            current_signal = 'SELL'
        
        # RSI ?좏샇
        if latest['RSI'] < 30:
            signals.append({
                'type': 'BUY',
                'reason': 'RSI 怨쇰ℓ??,
                'timestamp': latest['timestamp'],
                'price': latest['close']
            })
        elif latest['RSI'] > 70:
            signals.append({
                'type': 'SELL',
                'reason': 'RSI 怨쇰ℓ??, 
                'timestamp': latest['timestamp'],
                'price': latest['close']
            })
        
        # 蹂쇰┛? 諛대뱶 ?좏샇
        if latest['close'] < latest['BB_lower']:
            signals.append({
                'type': 'BUY',
                'reason': '蹂쇰┛? 諛대뱶 ?섎떒 ?곗튂',
                'timestamp': latest['timestamp'],
                'price': latest['close']
            })
        elif latest['close'] > latest['BB_upper']:
            signals.append({
                'type': 'SELL',
                'reason': '蹂쇰┛? 諛대뱶 ?곷떒 ?곗튂',
                'timestamp': latest['timestamp'],
                'price': latest['close']
            })
        
        return {
            'signals': signals,
            'current_signal': current_signal,
            'rsi': latest['RSI'],
            'macd': latest['MACD'],
            'price_vs_ema20': ((latest['close'] - latest['EMA_20']) / latest['EMA_20']) * 100
        }
    
    def create_candlestick_chart(self, df: pd.DataFrame, signals: Dict) -> go.Figure:
        """罹붾뱾?ㅽ떛 李⑦듃 ?앹꽦"""
        # ?쒕툕?뚮’ ?앹꽦 (媛寃⑹감?? RSI, MACD)
        fig = sp.make_subplots(
            rows=3, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.03,
            subplot_titles=('媛寃?李⑦듃', 'RSI', 'MACD'),
            row_heights=[0.6, 0.2, 0.2]
        )
        
        # 罹붾뱾?ㅽ떛 李⑦듃
        candlestick = go.Candlestick(
            x=df['timestamp'],
            open=df['open'],
            high=df['high'], 
            low=df['low'],
            close=df['close'],
            name='媛寃?,
            increasing_line_color='#00ff88',
            decreasing_line_color='#ff4444'
        )
        fig.add_trace(candlestick, row=1, col=1)
        
        # ?대룞?됯퇏??
        fig.add_trace(go.Scatter(
            x=df['timestamp'], y=df['EMA_20'],
            mode='lines', name='EMA 20',
            line=dict(color='#ffa500', width=2)
        ), row=1, col=1)
        
        fig.add_trace(go.Scatter(
            x=df['timestamp'], y=df['EMA_50'],
            mode='lines', name='EMA 50', 
            line=dict(color='#ff6b6b', width=2)
        ), row=1, col=1)
        
        # 蹂쇰┛? 諛대뱶
        fig.add_trace(go.Scatter(
            x=df['timestamp'], y=df['BB_upper'],
            mode='lines', name='BB Upper',
            line=dict(color='rgba(173,216,230,0.5)', width=1),
            showlegend=False
        ), row=1, col=1)
        
        fig.add_trace(go.Scatter(
            x=df['timestamp'], y=df['BB_lower'],
            mode='lines', name='BB Lower',
            line=dict(color='rgba(173,216,230,0.5)', width=1),
            fill='tonexty', fillcolor='rgba(173,216,230,0.1)',
            showlegend=False
        ), row=1, col=1)
        
        # ?몃젅?대뵫 ?좏샇 留덉빱
        for signal in signals.get('signals', []):
            color = '#00ff00' if signal['type'] == 'BUY' else '#ff0000'
            symbol = 'triangle-up' if signal['type'] == 'BUY' else 'triangle-down'
            
            fig.add_trace(go.Scatter(
                x=[signal['timestamp']], y=[signal['price']],
                mode='markers', name=f"{signal['type']} ?좏샇",
                marker=dict(color=color, size=15, symbol=symbol),
                text=signal['reason'], textposition="top center",
                showlegend=False
            ), row=1, col=1)
        
        # RSI
        fig.add_trace(go.Scatter(
            x=df['timestamp'], y=df['RSI'],
            mode='lines', name='RSI',
            line=dict(color='#9467bd', width=2)
        ), row=2, col=1)
        
        # RSI 湲곗???
        fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
        fig.add_hline(y=50, line_dash="dot", line_color="gray", row=2, col=1)
        
        # MACD
        fig.add_trace(go.Scatter(
            x=df['timestamp'], y=df['MACD'],
            mode='lines', name='MACD',
            line=dict(color='#2ca02c', width=2)
        ), row=3, col=1)
        
        fig.add_trace(go.Scatter(
            x=df['timestamp'], y=df['MACD_signal'],
            mode='lines', name='Signal',
            line=dict(color='#d62728', width=2)
        ), row=3, col=1)
        
        # MACD ?덉뒪?좉렇??
        colors = ['green' if val >= 0 else 'red' for val in df['MACD_histogram']]
        fig.add_trace(go.Bar(
            x=df['timestamp'], y=df['MACD_histogram'],
            name='Histogram', marker_color=colors,
            opacity=0.6
        ), row=3, col=1)
        
        # ?덉씠?꾩썐 ?ㅼ젙
        fig.update_layout(
            title=f'?ㅼ떆媛?李⑦듃 - BTC/USDT (?낅뜲?댄듃: {datetime.now().strftime("%H:%M:%S")})',
            height=800,
            xaxis_rangeslider_visible=False,
            template='plotly_dark',
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right", 
                x=1
            )
        )
        
        # Y異??ㅼ젙
        fig.update_yaxes(title_text="媛寃?(USDT)", row=1, col=1)
        fig.update_yaxes(title_text="RSI", range=[0, 100], row=2, col=1)
        fig.update_yaxes(title_text="MACD", row=3, col=1)
        
        return fig
    
    def get_current_positions(self) -> Dict:
        """?꾩옱 ?ъ????뺣낫 媛?몄삤湲?""
        try:
            response = requests.get(f"{self.api_base}/status", timeout=3)
            if response.status_code == 200:
                return response.json()
            return {}
        except:
            return {}

def create_market_overview():
    """?쒖옣 媛쒖슂 ?꾩젽"""
    st.subheader("?뱤 ?쒖옣 媛쒖슂")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("BTC/USDT", "65,234.56", "1.23%", delta_color="normal")
    with col2:
        st.metric("ETH/USDT", "3,456.78", "-0.45%", delta_color="inverse")
    with col3:
        st.metric("24?쒓컙 嫄곕옒??, "1.2B", "15.6%")
    with col4:
        st.metric("Fear & Greed", "72", "5", delta_color="normal")

def create_signal_panel(signals: Dict):
    """?좏샇 ?⑤꼸"""
    st.subheader("?렞 ?몃젅?대뵫 ?좏샇")
    
    current = signals.get('current_signal', 'HOLD')
    
    # ?꾩옱 ?좏샇 ?쒖떆
    if current == 'BUY':
        st.success(f"?윟 ?꾩옱 ?좏샇: {current}")
    elif current == 'SELL':
        st.error(f"?뵶 ?꾩옱 ?좏샇: {current}")
    else:
        st.info(f"???꾩옱 ?좏샇: {current}")
    
    # 吏???붿빟
    col1, col2, col3 = st.columns(3)
    
    with col1:
        rsi = signals.get('rsi', 50)
        rsi_color = "green" if rsi < 30 else "red" if rsi > 70 else "blue"
        st.metric("RSI", f"{rsi:.1f}", delta_color="off")
        
    with col2:
        macd = signals.get('macd', 0)
        st.metric("MACD", f"{macd:.2f}", delta_color="off")
        
    with col3:
        price_vs_ema = signals.get('price_vs_ema20', 0)
        st.metric("媛寃?vs EMA20", f"{price_vs_ema:.2f}%", delta_color="normal")
    
    # 理쒓렐 ?좏샇??
    recent_signals = signals.get('signals', [])
    if recent_signals:
        st.write("**理쒓렐 ?좏샇:**")
        for signal in recent_signals[-3:]:  # 理쒓렐 3媛?
            signal_time = signal['timestamp'].strftime("%H:%M:%S")
            if signal['type'] == 'BUY':
                st.success(f"?윟 {signal_time} - {signal['reason']}")
            else:
                st.error(f"?뵶 {signal_time} - {signal['reason']}")

def main():
    """硫붿씤 李⑦듃 ?좏뵆由ъ??댁뀡"""
    st.set_page_config(
        page_title="PassivBot ?ㅼ떆媛?李⑦듃",
        page_icon="?뱢",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("?뱢 PassivBot ?ㅼ떆媛?李⑦듃 ?쒖뒪??)
    
    # ?ъ씠?쒕컮 ?ㅼ젙
    with st.sidebar:
        st.header("?숋툘 李⑦듃 ?ㅼ젙")
        
        symbol = st.selectbox("?щ낵", ["BTC-USDT", "ETH-USDT", "BNB-USDT"])
        timeframe = st.selectbox("?쒓컙遊?, ["1m", "5m", "15m", "1h", "4h", "1d"])
        auto_refresh = st.checkbox("?먮룞 ?덈줈怨좎묠", value=True)
        _refresh_interval = st.session_state.get('refresh_interval', 10)
        _refresh_interval = _coerce_number(_refresh_interval, default=10, to_type=int)
        refresh_interval = st.slider("?덈줈怨좎묠 媛꾧꺽 (珥?", 5, 60, _refresh_interval)

        if st.button("?뱤 ?섎룞 ?덈줈怨좎묠"):
            st.rerun()
    
    # ?ㅼ떆媛?李⑦듃 ?앹꽦
    chart_system = RealTimeChart()
    
    # ?먮룞 ?덈줈怨좎묠
    if auto_refresh:
        placeholder = st.empty()
        with placeholder.container():
            # ?쒖옣 媛쒖슂
            create_market_overview()
            
            st.divider()
            
            # ?곗씠??媛?몄삤湲?諛?泥섎━
            with st.spinner("李⑦듃 ?곗씠??濡쒕뵫 以?.."):
                df = chart_system.fetch_market_data(symbol, timeframe)
                
                if not df.empty:
                    df_with_indicators = chart_system.calculate_technical_indicators(df)
                    signals = chart_system.get_trading_signals(df_with_indicators)
                    
                    # 硫붿씤 李⑦듃? ?좏샇 ?⑤꼸
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        # 李⑦듃 ?쒖떆
                        fig = chart_system.create_candlestick_chart(df_with_indicators, signals)
                        st.plotly_chart(fig, use_container_width=True)
                    
                    with col2:
                        # ?좏샇 ?⑤꼸
                        create_signal_panel(signals)
                        
                        st.divider()
                        
                        # ?ъ????뺣낫
                        st.subheader("?뮳 ?꾩옱 ?ъ???)
                        positions = chart_system.get_current_positions()
                        if positions:
                            st.json(positions)
                        else:
                            st.info("?ъ????뺣낫瑜?遺덈윭?????놁뒿?덈떎.")
                
                time.sleep(refresh_interval)
                st.rerun()
    else:
        # ?섎룞 紐⑤뱶
        create_market_overview()
        st.divider()
        
        df = chart_system.fetch_market_data(symbol, timeframe)
        
        if not df.empty:
            df_with_indicators = chart_system.calculate_technical_indicators(df)
            signals = chart_system.get_trading_signals(df_with_indicators)
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                fig = chart_system.create_candlestick_chart(df_with_indicators, signals)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                create_signal_panel(signals)
                
                st.divider()
                
                st.subheader("?뮳 ?꾩옱 ?ъ???)
                positions = chart_system.get_current_positions()
                if positions:
                    st.json(positions)
                else:
                    st.info("?ъ????뺣낫瑜?遺덈윭?????놁뒿?덈떎.")

if __name__ == "__main__":
    main()

