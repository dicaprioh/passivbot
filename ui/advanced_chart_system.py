"""
怨좉툒 李⑦듃 ?쒖뒪??with 蹂댁“吏??愿由?
Advanced Chart System with Technical Indicator Management
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.subplots as sp
import pandas as pd
import numpy as np
import json
import os
from datetime import datetime, timedelta
import time
from pathlib import Path
from typing import Dict, List, Optional, Any


# Helper: safely coerce a value to int or float for Streamlit numeric widgets
def _coerce_number(value, default=None, to_type=float):
    """Try to coerce value (which may be dict/str/etc.) to a numeric type.
    Returns default if coercion fails.
    to_type: float or int
    """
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

class IndicatorConfig:
    """蹂댁“吏???ㅼ젙 愿由??대옒??""
    
    def __init__(self):
        self.config_file = Path("configs/chart_indicators.json")
        self.default_indicators = {
            "moving_averages": {
                "enabled": True,
                "indicators": {
                    "SMA_20": {"enabled": True, "period": 20, "color": "#FF6B6B", "line_width": 2},
                    "SMA_50": {"enabled": True, "period": 50, "color": "#4ECDC4", "line_width": 2},
                    "EMA_12": {"enabled": False, "period": 12, "color": "#45B7D1", "line_width": 1},
                    "EMA_26": {"enabled": False, "period": 26, "color": "#96CEB4", "line_width": 1},
                }
            },
            "oscillators": {
                "enabled": True,
                "indicators": {
                    "RSI": {
                        "enabled": True,
                        "period": 14,
                        "overbought": 70,
                        "oversold": 30,
                        "color": "#9B59B6"
                    },
                    "Stochastic": {
                        "enabled": False,
                        "k_period": 14,
                        "d_period": 3,
                        "overbought": 80,
                        "oversold": 20,
                        "color": "#E67E22"
                    },
                    "Williams_R": {
                        "enabled": False,
                        "period": 14,
                        "overbought": -20,
                        "oversold": -80,
                        "color": "#E74C3C"
                    }
                }
            },
            "trend_indicators": {
                "enabled": True,
                "indicators": {
                    "MACD": {
                        "enabled": True,
                        "fast_period": 12,
                        "slow_period": 26,
                        "signal_period": 9,
                        "colors": {
                            "macd": "#3498DB",
                            "signal": "#E74C3C",
                            "histogram": "#95A5A6"
                        }
                    },
                    "Bollinger_Bands": {
                        "enabled": True,
                        "period": 20,
                        "std_dev": 2,
                        "colors": {
                            "upper": "#F39C12",
                            "middle": "#E67E22", 
                            "lower": "#D35400"
                        }
                    },
                    "ADX": {
                        "enabled": False,
                        "period": 14,
                        "threshold": 25,
                        "color": "#8E44AD"
                    }
                }
            },
            "volume_indicators": {
                "enabled": True,
                "indicators": {
                    "Volume": {
                        "enabled": True,
                        "color_up": "#26A69A",
                        "color_down": "#EF5350"
                    },
                    "Volume_SMA": {
                        "enabled": False,
                        "period": 20,
                        "color": "#FF9800"
                    },
                    "OBV": {
                        "enabled": False,
                        "color": "#607D8B"
                    }
                }
            }
        }
    
    def load_config(self) -> Dict[str, Any]:
        """?ㅼ젙 ?뚯씪 濡쒕뱶"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            st.warning(f"?ㅼ젙 濡쒕뱶 ?ㅽ뙣: {e}")
        
        return self.default_indicators
    
    def save_config(self, config: Dict[str, Any]) -> bool:
        """?ㅼ젙 ?뚯씪 ???""
        try:
            self.config_file.parent.mkdir(exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            st.error(f"?ㅼ젙 ????ㅽ뙣: {e}")
            return False
    
    def reset_to_default(self) -> Dict[str, Any]:
        """湲곕낯 ?ㅼ젙?쇰줈 由ъ뀑"""
        if self.save_config(self.default_indicators):
            return self.default_indicators
        return self.load_config()

class AdvancedChart:
    """怨좉툒 李⑦듃 ?쒖뒪??""
    
    def __init__(self):
        self.indicator_config = IndicatorConfig()
        self.chart_config = {
            "height": 800,
            "theme": "plotly_dark",
            "show_rangeslider": False,
            "show_volume": True
        }
    
    def generate_sample_data(self, symbol: str = "BTC-USDT", periods: int = 200, timeframe: str = "5m") -> pd.DataFrame:
        """?섑뵆 ?곗씠???앹꽦.
        timeframe: '5m','15m','1h','4h','1d' ?깆쓽 臾몄옄?대줈 罹붾뱾 二쇨린瑜?吏?뺥빀?덈떎.
        """
        np.random.seed(42)

        # 湲곕낯 媛寃??ㅼ젙
        base_prices = {
            "BTC-USDT": 65000,
            "ETH-USDT": 3500,
            "SOL-USDT": 150,
            "ADA-USDT": 0.5
        }
        base_price = base_prices.get(symbol, 65000)

        # ?쒓컙 ?곗씠?? timeframe???곕씪 pandas freq 寃곗젙
        freq_map = {"5m": "5T", "15m": "15T", "1h": "1H", "4h": "4H", "1d": "1D"}
        freq = freq_map.get(timeframe, "5T")
        end_time = datetime.now()
        timestamps = pd.date_range(end=end_time, periods=periods, freq=freq)

        # 媛寃??곗씠???앹꽦 (?쒕뜡 ?뚰겕 + ?몄씠利?
        prices = []
        current_price = base_price

        for i in range(periods):
            trend = 0.0001 if i < periods * 0.7 else -0.0002
            noise = np.random.normal(0, 0.008)
            change = trend + noise
            current_price = max(current_price * (1 + change), base_price * 0.5)

            high = current_price * (1 + abs(np.random.normal(0, 0.003)))
            low = current_price * (1 - abs(np.random.normal(0, 0.003)))
            close = current_price
            open_price = prices[-1]['close'] if prices else current_price

            prices.append({
                'timestamp': timestamps[i],
                'open': open_price,
                'high': max(high, open_price, close),
                'low': min(low, open_price, close),
                'close': close,
                'volume': np.random.uniform(100000, 500000)
            })

        df = pd.DataFrame(prices)
        df.set_index('timestamp', inplace=True)
        return df
    
    def calculate_indicators(self, df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """?ㅼ젙???곕씪 蹂댁“吏??怨꾩궛"""
        if df.empty:
            return df
        
        df = df.copy()
        
        # ?대룞?됯퇏??
        if config.get("moving_averages", {}).get("enabled", False):
            ma_indicators = config["moving_averages"]["indicators"]
            
            for indicator_name, settings in ma_indicators.items():
                if settings.get("enabled", False):
                    period = settings.get("period", 20)
                    if indicator_name.startswith("SMA"):
                        df[indicator_name] = df['close'].rolling(window=period).mean()
                    elif indicator_name.startswith("EMA"):
                        df[indicator_name] = df['close'].ewm(span=period).mean()
        
        # ?ㅼ떎?덉씠??
        if config.get("oscillators", {}).get("enabled", False):
            osc_indicators = config["oscillators"]["indicators"]
            
            # RSI
            if osc_indicators.get("RSI", {}).get("enabled", False):
                period = osc_indicators["RSI"].get("period", 14)
                delta = df['close'].diff()
                gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
                rs = gain / loss
                df['RSI'] = 100 - (100 / (1 + rs))
            
            # Stochastic
            if osc_indicators.get("Stochastic", {}).get("enabled", False):
                k_period = osc_indicators["Stochastic"].get("k_period", 14)
                d_period = osc_indicators["Stochastic"].get("d_period", 3)
                
                low_min = df['low'].rolling(window=k_period).min()
                high_max = df['high'].rolling(window=k_period).max()
                df['Stoch_K'] = 100 * (df['close'] - low_min) / (high_max - low_min)
                df['Stoch_D'] = df['Stoch_K'].rolling(window=d_period).mean()
            
            # Williams %R
            if osc_indicators.get("Williams_R", {}).get("enabled", False):
                period = osc_indicators["Williams_R"].get("period", 14)
                high_max = df['high'].rolling(window=period).max()
                low_min = df['low'].rolling(window=period).min()
                df['Williams_R'] = -100 * (high_max - df['close']) / (high_max - low_min)
        
        # ?몃젋??吏??
        if config.get("trend_indicators", {}).get("enabled", False):
            trend_indicators = config["trend_indicators"]["indicators"]
            
            # MACD
            if trend_indicators.get("MACD", {}).get("enabled", False):
                fast = trend_indicators["MACD"].get("fast_period", 12)
                slow = trend_indicators["MACD"].get("slow_period", 26)
                signal = trend_indicators["MACD"].get("signal_period", 9)
                
                exp1 = df['close'].ewm(span=fast).mean()
                exp2 = df['close'].ewm(span=slow).mean()
                df['MACD'] = exp1 - exp2
                df['MACD_Signal'] = df['MACD'].ewm(span=signal).mean()
                df['MACD_Histogram'] = df['MACD'] - df['MACD_Signal']
            
            # Bollinger Bands
            if trend_indicators.get("Bollinger_Bands", {}).get("enabled", False):
                period = trend_indicators["Bollinger_Bands"].get("period", 20)
                std_dev = trend_indicators["Bollinger_Bands"].get("std_dev", 2)
                
                df['BB_Middle'] = df['close'].rolling(window=period).mean()
                bb_std = df['close'].rolling(window=period).std()
                df['BB_Upper'] = df['BB_Middle'] + (bb_std * std_dev)
                df['BB_Lower'] = df['BB_Middle'] - (bb_std * std_dev)
        
        # 蹂쇰ⅷ 吏??
        if config.get("volume_indicators", {}).get("enabled", False):
            vol_indicators = config["volume_indicators"]["indicators"]
            
            # Volume SMA
            if vol_indicators.get("Volume_SMA", {}).get("enabled", False):
                period = vol_indicators["Volume_SMA"].get("period", 20)
                df['Volume_SMA'] = df['volume'].rolling(window=period).mean()
            
            # OBV (On-Balance Volume)
            if vol_indicators.get("OBV", {}).get("enabled", False):
                df['OBV'] = (np.sign(df['close'].diff()) * df['volume']).cumsum()
        
        return df
    
    def create_chart(self, df: pd.DataFrame, symbol: str, config: Dict[str, Any]) -> go.Figure:
        """李⑦듃 ?앹꽦"""
        # ?쒕툕?뚮’ 援ъ꽦 寃곗젙
        subplot_titles = ["Price Chart"]
        subplot_specs = [{"secondary_y": False}]
        rows = 1
        
        # ?ㅼ떎?덉씠?곌? ?쒖꽦?붾맂 寃쎌슦 ?쒕툕?뚮’ 異붽?
        osc_enabled = any([
            config.get("oscillators", {}).get("indicators", {}).get("RSI", {}).get("enabled", False),
            config.get("oscillators", {}).get("indicators", {}).get("Stochastic", {}).get("enabled", False),
            config.get("oscillators", {}).get("indicators", {}).get("Williams_R", {}).get("enabled", False)
        ])
        
        macd_enabled = config.get("trend_indicators", {}).get("indicators", {}).get("MACD", {}).get("enabled", False)
        volume_enabled = config.get("volume_indicators", {}).get("indicators", {}).get("Volume", {}).get("enabled", False)
        
        if osc_enabled:
            subplot_titles.append("Oscillators")
            subplot_specs.append({"secondary_y": False})
            rows += 1
        
        if macd_enabled:
            subplot_titles.append("MACD")
            subplot_specs.append({"secondary_y": False})
            rows += 1
        
        if volume_enabled:
            subplot_titles.append("Volume")
            subplot_specs.append({"secondary_y": False})
            rows += 1
        
        # ?쒕툕?뚮’ ?앹꽦
        fig = sp.make_subplots(
            rows=rows,
            cols=1,
            subplot_titles=subplot_titles,
            specs=[[spec] for spec in subplot_specs],
            vertical_spacing=0.05,
            row_heights=[0.6] + [0.4/(rows-1)]*(rows-1) if rows > 1 else [1.0]
        )
        
        # 罹붾뱾?ㅽ떛 李⑦듃
        candlestick = go.Candlestick(
            x=df.index,
            open=df['open'],
            high=df['high'],
            low=df['low'],
            close=df['close'],
            name=symbol,
            increasing_line_color='#26A69A',
            decreasing_line_color='#EF5350'
        )
        fig.add_trace(candlestick, row=1, col=1)
        
        current_row = 1
        
        # ?대룞?됯퇏??異붽?
        if config.get("moving_averages", {}).get("enabled", False):
            ma_indicators = config["moving_averages"]["indicators"]
            for indicator_name, settings in ma_indicators.items():
                if settings.get("enabled", False) and indicator_name in df.columns:
                    fig.add_trace(
                        go.Scatter(
                            x=df.index,
                            y=df[indicator_name],
                            mode='lines',
                            name=indicator_name,
                            line=dict(color=settings.get("color", "#FF6B6B"), width=settings.get("line_width", 2))
                        ),
                        row=1, col=1
                    )
        
        # Bollinger Bands 異붽?
        if (config.get("trend_indicators", {}).get("enabled", False) and 
            config.get("trend_indicators", {}).get("indicators", {}).get("Bollinger_Bands", {}).get("enabled", False)):
            bb_config = config["trend_indicators"]["indicators"]["Bollinger_Bands"]
            colors = bb_config.get("colors", {})
            
            if all(col in df.columns for col in ['BB_Upper', 'BB_Middle', 'BB_Lower']):
                # ?곷떒 諛대뱶
                fig.add_trace(
                    go.Scatter(
                        x=df.index, y=df['BB_Upper'], mode='lines',
                        name='BB Upper', line=dict(color=colors.get("upper", "#F39C12"), width=1)
                    ), row=1, col=1
                )
                # 以묎컙 諛대뱶
                fig.add_trace(
                    go.Scatter(
                        x=df.index, y=df['BB_Middle'], mode='lines',
                        name='BB Middle', line=dict(color=colors.get("middle", "#E67E22"), width=1)
                    ), row=1, col=1
                )
                # ?섎떒 諛대뱶
                fig.add_trace(
                    go.Scatter(
                        x=df.index, y=df['BB_Lower'], mode='lines',
                        name='BB Lower', line=dict(color=colors.get("lower", "#D35400"), width=1),
                        fill='tonexty', fillcolor='rgba(243, 156, 18, 0.1)'
                    ), row=1, col=1
                )
        
        # ?ㅼ떎?덉씠???쒕툕?뚮’
        if osc_enabled:
            current_row += 1
            osc_indicators = config.get("oscillators", {}).get("indicators", {})
            
            # RSI
            if osc_indicators.get("RSI", {}).get("enabled", False) and 'RSI' in df.columns:
                rsi_config = osc_indicators["RSI"]
                fig.add_trace(
                    go.Scatter(
                        x=df.index, y=df['RSI'], mode='lines',
                        name='RSI', line=dict(color=rsi_config.get("color", "#9B59B6"))
                    ), row=current_row, col=1
                )
                
                # RSI 湲곗???
                fig.add_hline(y=rsi_config.get("overbought", 70), line_dash="dash", 
                             line_color="red", row=current_row, col=1)
                fig.add_hline(y=rsi_config.get("oversold", 30), line_dash="dash", 
                             line_color="green", row=current_row, col=1)
            
            # Stochastic
            if (osc_indicators.get("Stochastic", {}).get("enabled", False) and 
                'Stoch_K' in df.columns and 'Stoch_D' in df.columns):
                stoch_config = osc_indicators["Stochastic"]
                fig.add_trace(
                    go.Scatter(
                        x=df.index, y=df['Stoch_K'], mode='lines',
                        name='Stoch %K', line=dict(color=stoch_config.get("color", "#E67E22"))
                    ), row=current_row, col=1
                )
                fig.add_trace(
                    go.Scatter(
                        x=df.index, y=df['Stoch_D'], mode='lines',
                        name='Stoch %D', line=dict(color="#F39C12")
                    ), row=current_row, col=1
                )
            
            # Williams %R
            if osc_indicators.get("Williams_R", {}).get("enabled", False) and 'Williams_R' in df.columns:
                wr_config = osc_indicators["Williams_R"]
                fig.add_trace(
                    go.Scatter(
                        x=df.index, y=df['Williams_R'], mode='lines',
                        name='Williams %R', line=dict(color=wr_config.get("color", "#E74C3C"))
                    ), row=current_row, col=1
                )
        
        # MACD ?쒕툕?뚮’
        if macd_enabled and all(col in df.columns for col in ['MACD', 'MACD_Signal', 'MACD_Histogram']):
            current_row += 1
            macd_config = config["trend_indicators"]["indicators"]["MACD"]
            colors = macd_config.get("colors", {})
            
            # MACD ?쇱씤
            fig.add_trace(
                go.Scatter(
                    x=df.index, y=df['MACD'], mode='lines',
                    name='MACD', line=dict(color=colors.get("macd", "#3498DB"))
                ), row=current_row, col=1
            )
            
            # Signal ?쇱씤
            fig.add_trace(
                go.Scatter(
                    x=df.index, y=df['MACD_Signal'], mode='lines',
                    name='Signal', line=dict(color=colors.get("signal", "#E74C3C"))
                ), row=current_row, col=1
            )
            
            # Histogram
            colors_hist = ['green' if x >= 0 else 'red' for x in df['MACD_Histogram']]
            fig.add_trace(
                go.Bar(
                    x=df.index, y=df['MACD_Histogram'],
                    name='MACD Histogram',
                    marker_color=colors_hist,
                    opacity=0.7
                ), row=current_row, col=1
            )
        
        # 蹂쇰ⅷ ?쒕툕?뚮’
        if volume_enabled:
            current_row += 1
            vol_config = config.get("volume_indicators", {}).get("indicators", {}).get("Volume", {})
            
            # 蹂쇰ⅷ 留됰?
            colors_vol = [vol_config.get("color_up", "#26A69A") if df['close'].iloc[i] >= df['open'].iloc[i] 
                         else vol_config.get("color_down", "#EF5350") for i in range(len(df))]
            
            fig.add_trace(
                go.Bar(
                    x=df.index, y=df['volume'],
                    name='Volume',
                    marker_color=colors_vol,
                    opacity=0.7
                ), row=current_row, col=1
            )
            
            # Volume SMA
            if (config.get("volume_indicators", {}).get("indicators", {}).get("Volume_SMA", {}).get("enabled", False) 
                and 'Volume_SMA' in df.columns):
                vol_sma_config = config["volume_indicators"]["indicators"]["Volume_SMA"]
                fig.add_trace(
                    go.Scatter(
                        x=df.index, y=df['Volume_SMA'], mode='lines',
                        name='Volume SMA', line=dict(color=vol_sma_config.get("color", "#FF9800"))
                    ), row=current_row, col=1
                )
        
        # ?덉씠?꾩썐 ?ㅼ젙
        fig.update_layout(
            title=f"{symbol} - 怨좉툒 李⑦듃 遺꾩꽍",
            xaxis_rangeslider_visible=False,
            height=self.chart_config["height"],
            template=self.chart_config["theme"],
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        return fig

def create_indicator_settings_ui():
    """蹂댁“吏???ㅼ젙 UI"""
    st.subheader("?뵩 蹂댁“吏???ㅼ젙")
    
    indicator_config = IndicatorConfig()
    config = indicator_config.load_config()
    
    # ?ㅼ젙 ??
    tab1, tab2, tab3, tab4 = st.tabs(["?뱢 ?대룞?됯퇏", "?뱤 ?ㅼ떎?덉씠??, "?뱣 ?몃젋??, "?뱤 蹂쇰ⅷ"])
    
    with tab1:
        st.markdown("#### ?대룞?됯퇏???ㅼ젙")
        
        ma_enabled = st.checkbox("?대룞?됯퇏???쒖꽦??, 
                                value=config.get("moving_averages", {}).get("enabled", False),
                                key="ma_enabled")
        config["moving_averages"]["enabled"] = ma_enabled
        
        if ma_enabled:
            ma_indicators = config["moving_averages"]["indicators"]
            
            for indicator_name, settings in ma_indicators.items():
                col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
                
                with col1:
                    enabled = st.checkbox(f"{indicator_name}", 
                                        value=settings.get("enabled", False),
                                        key=f"{indicator_name}_enabled")
                    settings["enabled"] = enabled
                
                if enabled:
                    with col2:
                        period = st.number_input(f"湲곌컙", value=_coerce_number(settings.get("period", 20), default=20, to_type=int),
                                                   min_value=1, max_value=200, key=f"{indicator_name}_period")
                        settings["period"] = period
                    
                    with col3:
                        color = st.color_picker(f"?됱긽", value=settings.get("color", "#FF6B6B"),
                                              key=f"{indicator_name}_color")
                        settings["color"] = color
                    
                    with col4:
                        line_width = st.slider(f"??援듦린", min_value=1, max_value=5,
                                             value=_coerce_number(settings.get("line_width", 2), default=2, to_type=int),
                                             key=f"{indicator_name}_width")
                        settings["line_width"] = line_width
    
    with tab2:
        st.markdown("#### ?ㅼ떎?덉씠???ㅼ젙")
        
        osc_enabled = st.checkbox("?ㅼ떎?덉씠???쒖꽦??,
                                 value=config.get("oscillators", {}).get("enabled", False),
                                 key="osc_enabled")
        config["oscillators"]["enabled"] = osc_enabled
        
        if osc_enabled:
            osc_indicators = config["oscillators"]["indicators"]
            
            # RSI ?ㅼ젙
            rsi_settings = osc_indicators["RSI"]
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                rsi_enabled = st.checkbox("RSI", value=rsi_settings.get("enabled", False), key="rsi_enabled")
                rsi_settings["enabled"] = rsi_enabled
            
            if rsi_enabled:
                with col2:
                    rsi_period = st.number_input("RSI 湲곌컙", value=_coerce_number(rsi_settings.get("period", 14), default=14, to_type=int),
                                               min_value=2, max_value=50, key="rsi_period")
                    rsi_settings["period"] = rsi_period
                with col3:
                    rsi_overbought = st.number_input("怨쇰ℓ??, value=_coerce_number(rsi_settings.get("overbought", 70), default=70, to_type=int),
                                                   min_value=50, max_value=90, key="rsi_overbought")
                    rsi_settings["overbought"] = rsi_overbought
                with col4:
                    rsi_oversold = st.number_input("怨쇰ℓ??, value=_coerce_number(rsi_settings.get("oversold", 30), default=30, to_type=int),
                                                 min_value=10, max_value=50, key="rsi_oversold")
                    rsi_settings["oversold"] = rsi_oversold
            
            # Stochastic ?ㅼ젙
            stoch_settings = osc_indicators["Stochastic"]
            st.markdown("**Stochastic ?ㅼ젙**")
            col1, col2, col3 = st.columns(3)
            with col1:
                stoch_enabled = st.checkbox("Stochastic", value=stoch_settings.get("enabled", False), key="stoch_enabled")
                stoch_settings["enabled"] = stoch_enabled
            
            if stoch_enabled:
                with col2:
                    k_period = st.number_input("K 湲곌컙", value=_coerce_number(stoch_settings.get("k_period", 14), default=14, to_type=int),
                                             min_value=5, max_value=50, key="stoch_k")
                    stoch_settings["k_period"] = k_period
                with col3:
                    d_period = st.number_input("D 湲곌컙", value=_coerce_number(stoch_settings.get("d_period", 3), default=3, to_type=int),
                                             min_value=1, max_value=10, key="stoch_d")
                    stoch_settings["d_period"] = d_period
    
    with tab3:
        st.markdown("#### ?몃젋??吏???ㅼ젙")
        
        trend_enabled = st.checkbox("?몃젋??吏???쒖꽦??,
                                   value=config.get("trend_indicators", {}).get("enabled", False),
                                   key="trend_enabled")
        config["trend_indicators"]["enabled"] = trend_enabled
        
        if trend_enabled:
            trend_indicators = config["trend_indicators"]["indicators"]
            
            # MACD ?ㅼ젙
            macd_settings = trend_indicators["MACD"]
            st.markdown("**MACD ?ㅼ젙**")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                macd_enabled = st.checkbox("MACD", value=macd_settings.get("enabled", False), key="macd_enabled")
                macd_settings["enabled"] = macd_enabled
            
            if macd_enabled:
                with col2:
                    fast_period = st.number_input("鍮좊ⅨEMA", value=_coerce_number(macd_settings.get("fast_period", 12), default=12, to_type=int),
                                                min_value=5, max_value=50, key="macd_fast")
                    macd_settings["fast_period"] = fast_period
                with col3:
                    slow_period = st.number_input("?먮┛EMA", value=_coerce_number(macd_settings.get("slow_period", 26), default=26, to_type=int),
                                                min_value=10, max_value=100, key="macd_slow")
                    macd_settings["slow_period"] = slow_period
                with col4:
                    signal_period = st.number_input("?쒓렇??, value=_coerce_number(macd_settings.get("signal_period", 9), default=9, to_type=int),
                                                  min_value=3, max_value=30, key="macd_signal")
                    macd_settings["signal_period"] = signal_period
            
            # Bollinger Bands ?ㅼ젙
            bb_settings = trend_indicators["Bollinger_Bands"]
            st.markdown("**蹂쇰┛? 諛대뱶 ?ㅼ젙**")
            col1, col2, col3 = st.columns(3)
            with col1:
                bb_enabled = st.checkbox("Bollinger Bands", value=bb_settings.get("enabled", False), key="bb_enabled")
                bb_settings["enabled"] = bb_enabled
            
            if bb_enabled:
                with col2:
                    bb_period = st.number_input("BB 湲곌컙", value=_coerce_number(bb_settings.get("period", 20), default=20, to_type=int),
                                              min_value=5, max_value=50, key="bb_period")
                    bb_settings["period"] = bb_period
                with col3:
                    bb_std = st.number_input("?쒖??몄감", value=_coerce_number(bb_settings.get("std_dev", 2.0), default=2.0, to_type=float),
                                           min_value=1.0, max_value=3.0, step=0.1, key="bb_std")
                    bb_settings["std_dev"] = bb_std
    
    with tab4:
        st.markdown("#### 蹂쇰ⅷ 吏???ㅼ젙")
        
        vol_enabled = st.checkbox("蹂쇰ⅷ 吏???쒖꽦??,
                                 value=config.get("volume_indicators", {}).get("enabled", False),
                                 key="vol_enabled")
        config["volume_indicators"]["enabled"] = vol_enabled
        
        if vol_enabled:
            vol_indicators = config["volume_indicators"]["indicators"]
            
            # Volume ?ㅼ젙
            volume_settings = vol_indicators["Volume"]
            col1, col2, col3 = st.columns(3)
            with col1:
                volume_enabled = st.checkbox("Volume", value=volume_settings.get("enabled", False), key="volume_enabled")
                volume_settings["enabled"] = volume_enabled
            
            if volume_enabled:
                with col2:
                    color_up = st.color_picker("?곸듅 ?됱긽", value=volume_settings.get("color_up", "#26A69A"), key="vol_up")
                    volume_settings["color_up"] = color_up
                with col3:
                    color_down = st.color_picker("?섎씫 ?됱긽", value=volume_settings.get("color_down", "#EF5350"), key="vol_down")
                    volume_settings["color_down"] = color_down
            
            # Volume SMA ?ㅼ젙
            vol_sma_settings = vol_indicators["Volume_SMA"]
            col1, col2, col3 = st.columns(3)
            with col1:
                vol_sma_enabled = st.checkbox("Volume SMA", value=vol_sma_settings.get("enabled", False), key="vol_sma_enabled")
                vol_sma_settings["enabled"] = vol_sma_enabled
            
            if vol_sma_enabled:
                with col2:
                    vol_sma_period = st.number_input("Volume SMA 湲곌컙", value=_coerce_number(vol_sma_settings.get("period", 20), default=20, to_type=int),
                                                   min_value=5, max_value=100, key="vol_sma_period")
                    vol_sma_settings["period"] = vol_sma_period
                with col3:
                    vol_sma_color = st.color_picker("Volume SMA ?됱긽", value=vol_sma_settings.get("color", "#FF9800"), key="vol_sma_color")
                    vol_sma_settings["color"] = vol_sma_color
    
    # ???由ъ뀑 踰꾪듉
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("?뮶 ?ㅼ젙 ???, key="save_indicator_config"):
            if indicator_config.save_config(config):
                st.success("??蹂댁“吏???ㅼ젙????λ릺?덉뒿?덈떎!")
                st.rerun()
            else:
                st.error("???ㅼ젙 ??μ뿉 ?ㅽ뙣?덉뒿?덈떎.")
    
    with col2:
        if st.button("?봽 湲곕낯媛믪쑝濡?由ъ뀑", key="reset_indicator_config"):
            config = indicator_config.reset_to_default()
            st.success("??湲곕낯 ?ㅼ젙?쇰줈 由ъ뀑?섏뿀?듬땲??")
            st.rerun()
    
    with col3:
        if st.button("?뱥 ?ㅼ젙 誘몃━蹂닿린", key="preview_config"):
            with st.expander("?꾩옱 ?ㅼ젙"):
                st.json(config)
    
    return config

# 李⑦듃 ?쒖뒪???ъ슜 ?덉젣
def display_advanced_chart():
    """怨좉툒 李⑦듃 ?쒖떆"""
    st.subheader("?뱢 怨좉툒 李⑦듃 遺꾩꽍")
    
    # 李⑦듃 ?ㅼ젙
    col1, col2, col3 = st.columns(3)
    with col1:
        symbol = st.selectbox("?щ낵 ?좏깮", ["BTC-USDT", "ETH-USDT", "SOL-USDT", "ADA-USDT"], key="chart_symbol")
    with col2:
        # Timeframe selector (affects how date range maps to number of periods)
        timeframe_options = ["5m", "15m", "1h", "4h", "1d"]
        default_tf = st.session_state.get("chart_timeframe", "5m")
        if default_tf not in timeframe_options:
            default_tf = "5m"
        timeframe = st.selectbox("Timeframe", options=timeframe_options, index=timeframe_options.index(default_tf), key="chart_timeframe")

        # Date duration: allow recent N periods or explicit date range
        duration_mode = st.radio("湲곌컙 ???, ["理쒓렐 N遊?, "?좎쭨 踰붿쐞"], index=0, key="chart_duration_mode")

        if duration_mode == "理쒓렐 N遊?:
            _sv = st.session_state.get("chart_periods", 200)
            _sv = _coerce_number(_sv, default=200, to_type=int)
            periods = st.number_input("?곗씠??湲곌컙 (遊???", min_value=50, max_value=500, value=_sv, key="chart_periods")
        else:
            today = datetime.now().date()
            default_start = today - timedelta(days=7)
            dr = st.date_input("湲곌컙 ?좏깮 (?쒖옉, 醫낅즺)", value=(default_start, today), key="chart_date_range")
            try:
                start_date, end_date = dr
            except Exception:
                start_date, end_date = dr, dr

            # Map timeframe to minutes per candle
            minutes_map = {"5m": 5, "15m": 15, "1h": 60, "4h": 240, "1d": 1440}
            mins = minutes_map.get(timeframe, 5)
            total_minutes = max(0, (end_date - start_date).days * 24 * 60)
            calc_periods = int(total_minutes / mins) if total_minutes > 0 else 50
            periods = max(50, min(500, calc_periods))
            # store computed periods for downstream widgets
            st.session_state['chart_periods'] = periods
    with col3:
        auto_refresh = st.checkbox("?먮룞 ?덈줈怨좎묠", value=False, key="chart_auto_refresh")
    
    # 蹂댁“吏???ㅼ젙 濡쒕뱶
    indicator_config = IndicatorConfig()
    config = indicator_config.load_config()

    # Technical indicator selector: flatten available indicators and let user choose which to display
    def _flatten_indicators(cfg: dict) -> list:
        items = []
        for group in cfg.values():
            inds = group.get('indicators', {})
            for name in inds.keys():
                items.append(name)
        return items

    available_indicators = _flatten_indicators(config)
    default_selected = [name for group in config.values() for name, s in group.get('indicators', {}).items() if s.get('enabled', False)]
    selected_inds = st.multiselect("?쒖떆??湲곗닠吏???좏깮", options=available_indicators, default=default_selected, key="chart_tech_indices")

    # Apply selection to runtime config: disable all, then enable selected
    for group in config.values():
        for name, s in group.get('indicators', {}).items():
            s['enabled'] = name in selected_inds
    
    # 李⑦듃 ?앹꽦 諛??쒖떆
    chart_system = AdvancedChart()
    
    try:
        # ?섑뵆 ?곗씠???앹꽦 (timeframe ?곸슜)
        df = chart_system.generate_sample_data(symbol, periods, timeframe=timeframe)

        # 蹂댁“吏??怨꾩궛
        df_with_indicators = chart_system.calculate_indicators(df, config)
        
        # 李⑦듃 ?앹꽦
        fig = chart_system.create_chart(df_with_indicators, symbol, config)
        
        # 李⑦듃 ?쒖떆
        st.plotly_chart(fig, use_container_width=True)
        
        # ?꾩옱 媛寃??뺣낫
        current_price = df['close'].iloc[-1]
        price_change = df['close'].iloc[-1] - df['close'].iloc[-2]
        price_change_pct = (price_change / df['close'].iloc[-2]) * 100
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("?꾩옱 媛寃?, f"${current_price:,.2f}", f"{price_change:+.2f} ({price_change_pct:+.2f}%)")
        with col2:
            st.metric("24?쒓컙 怨좉?", f"${df['high'].tail(24).max():,.2f}")
        with col3:
            st.metric("24?쒓컙 ?媛", f"${df['low'].tail(24).min():,.2f}")
        with col4:
            st.metric("嫄곕옒??, f"{df['volume'].iloc[-1]:,.0f}")
        
        # ?먮룞 ?덈줈怨좎묠
        if auto_refresh:
            time.sleep(5)
            st.rerun()
            
    except Exception as e:
        st.error(f"李⑦듃 ?앹꽦 ?ㅽ뙣: {e}")
        st.info("蹂댁“吏???ㅼ젙???뺤씤?댁＜?몄슂.")

