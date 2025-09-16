"""
怨좉툒 ?ㅼ젙 愿由??쒖뒪??
Advanced Settings Management System for PassivBot
"""

import streamlit as st
import json
import os
import datetime
import time
from pathlib import Path
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
import logging
from dataclasses import dataclass, asdict
import hashlib
import shutil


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

# ?섏씠吏 ?ㅼ젙
st.set_page_config(
    page_title="怨좉툒 ?ㅼ젙 愿由?, 
    page_icon="?숋툘",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 濡쒓퉭 ?ㅼ젙
# logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class AdvancedConfig:
    """怨좉툒 ?ㅼ젙 ?곗씠??援ъ“"""
    # 由ъ뒪??愿由?
    max_drawdown_percentage: float = 15.0
    daily_loss_limit: float = 5.0
    position_size_limit: float = 100000.0
    max_positions: int = 5
    stop_loss_percentage: float = 2.0
    take_profit_percentage: float = 6.0
    
    # 嫄곕옒 ?뚭퀬由ъ쬁
    algorithm_type: str = "grid"
    grid_levels: int = 10
    grid_spacing: float = 0.5
    rebalance_threshold: float = 2.0
    momentum_factor: float = 1.2
    volatility_adjustment: bool = True
    
    # ?쒖옣 議곌굔
    market_condition: str = "normal"  # normal, volatile, trending, sideways
    volatility_threshold: float = 0.02
    trend_strength_min: float = 0.3
    correlation_limit: float = 0.8
    
    # ?먮룞???ㅼ젙
    auto_trading_enabled: bool = False
    auto_rebalance: bool = True
    emergency_stop_enabled: bool = True
    notification_enabled: bool = True
    backup_frequency: str = "daily"  # hourly, daily, weekly
    
    # 怨좉툒 湲곕뒫
    machine_learning_enabled: bool = False
    sentiment_analysis: bool = False
    technical_indicators: List[str] = None
    custom_conditions: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.technical_indicators is None:
            self.technical_indicators = ["RSI", "MACD", "EMA"]
        if self.custom_conditions is None:
            self.custom_conditions = {}

class AdvancedSettingsManager:
    """怨좉툒 ?ㅼ젙 愿由??대옒??""
    
    def __init__(self):
        self.config_dir = Path("configs/advanced")
        self.backup_dir = Path("configs/advanced/backups")
        self.templates_dir = Path("configs/advanced/templates")
        
        # ?붾젆?좊━ ?앹꽦
        for directory in [self.config_dir, self.backup_dir, self.templates_dir]:
            directory.mkdir(parents=True, exist_ok=True)
        
        self.current_config: Optional[AdvancedConfig] = None
        
    def save_config(self, config: AdvancedConfig, filename: str) -> bool:
        """?ㅼ젙 ???""
        try:
            config_path = self.config_dir / f"{filename}.json"
            config_dict = asdict(config)
            
            # 硫뷀??곗씠??異붽?
            config_dict['_metadata'] = {
                'created_at': datetime.datetime.now().isoformat(),
                'version': '1.0',
                'checksum': self._calculate_checksum(config_dict)
            }
            
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config_dict, f, indent=2, ensure_ascii=False)
            
            # ?먮룞 諛깆뾽
            self._create_backup(config_dict, filename)
            
            logger.info(f"?ㅼ젙 ????꾨즺: {filename}")
            return True
            
        except Exception as e:
            logger.error(f"?ㅼ젙 ????ㅽ뙣: {e}")
            return False
    
    def load_config(self, filename: str) -> Optional[AdvancedConfig]:
        """?ㅼ젙 濡쒕뱶"""
        try:
            config_path = self.config_dir / f"{filename}.json"
            if not config_path.exists():
                return None
            
            with open(config_path, 'r', encoding='utf-8') as f:
                config_dict = json.load(f)
            
            # 硫뷀??곗씠??寃利?
            if '_metadata' in config_dict:
                stored_checksum = config_dict['_metadata'].get('checksum')
                del config_dict['_metadata']
                calculated_checksum = self._calculate_checksum(config_dict)
                
                if stored_checksum != calculated_checksum:
                    logger.warning(f"?ㅼ젙 ?뚯씪 臾닿껐???ㅻ쪟: {filename}")
                    return None
            
            # AdvancedConfig 媛앹껜濡?蹂??
            config = AdvancedConfig(**config_dict)
            logger.info(f"?ㅼ젙 濡쒕뱶 ?꾨즺: {filename}")
            return config
            
        except Exception as e:
            logger.error(f"?ㅼ젙 濡쒕뱶 ?ㅽ뙣: {e}")
            return None
    
    def _calculate_checksum(self, data: dict) -> str:
        """?ㅼ젙 ?곗씠??泥댄겕??怨꾩궛"""
        config_str = json.dumps(data, sort_keys=True)
        return hashlib.md5(config_str.encode()).hexdigest()
    
    def _create_backup(self, config_dict: dict, filename: str):
        """?먮룞 諛깆뾽 ?앹꽦"""
        try:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"{filename}_{timestamp}.json"
            backup_path = self.backup_dir / backup_filename
            
            with open(backup_path, 'w', encoding='utf-8') as f:
                json.dump(config_dict, f, indent=2, ensure_ascii=False)
            
            # ?ㅻ옒??諛깆뾽 ?뺣━ (理쒓렐 10媛쒕쭔 ?좎?)
            self._cleanup_old_backups(filename)
            
        except Exception as e:
            logger.error(f"諛깆뾽 ?앹꽦 ?ㅽ뙣: {e}")
    
    def _cleanup_old_backups(self, filename: str):
        """?ㅻ옒??諛깆뾽 ?뚯씪 ?뺣━"""
        try:
            backup_files = list(self.backup_dir.glob(f"{filename}_*.json"))
            backup_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            # 理쒓렐 10媛쒕? ?쒖쇅???섎㉧吏 ??젣
            for backup_file in backup_files[10:]:
                backup_file.unlink()
                
        except Exception as e:
            logger.error(f"諛깆뾽 ?뺣━ ?ㅽ뙣: {e}")
    
    def get_config_list(self) -> List[str]:
        """??λ맂 ?ㅼ젙 紐⑸줉 諛섑솚"""
        try:
            config_files = list(self.config_dir.glob("*.json"))
            return [f.stem for f in config_files]
        except Exception:
            return []
    
    def validate_config(self, config: AdvancedConfig) -> List[str]:
        """?ㅼ젙 ?좏슚??寃利?""
        errors = []
        
        # 由ъ뒪??愿由?寃利?
        if config.max_drawdown_percentage <= 0 or config.max_drawdown_percentage > 50:
            errors.append("理쒕? ?먯떎瑜좎? 0-50% ?ъ씠?ъ빞 ?⑸땲??)
        
        if config.daily_loss_limit <= 0 or config.daily_loss_limit > 20:
            errors.append("?쇱씪 ?먯떎 ?쒕룄??0-20% ?ъ씠?ъ빞 ?⑸땲??)
        
        if config.position_size_limit <= 0:
            errors.append("?ъ????ш린 ?쒕룄???묒닔?ъ빞 ?⑸땲??)
        
        if config.max_positions <= 0 or config.max_positions > 20:
            errors.append("理쒕? ?ъ????섎뒗 1-20 ?ъ씠?ъ빞 ?⑸땲??)
        
        # ?뚭퀬由ъ쬁 寃利?
        if config.algorithm_type not in ["grid", "dca", "momentum", "mean_reversion"]:
            errors.append("?뚭퀬由ъ쬁 ??낆씠 ?좏슚?섏? ?딆뒿?덈떎")
        
        if config.grid_levels <= 0 or config.grid_levels > 50:
            errors.append("洹몃━???덈꺼? 1-50 ?ъ씠?ъ빞 ?⑸땲??)
        
        return errors

# UI ?뚮뜑留??⑥닔??
def render_header():
    """?ㅻ뜑 ?뚮뜑留?""
    st.markdown("""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 2rem; border-radius: 15px; margin-bottom: 2rem; 
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);'>
        <h1 style='color: white; margin: 0; font-size: 2.5rem; text-align: center;'>
            ?숋툘 怨좉툒 ?ㅼ젙 愿由ъ꽱??
        </h1>
        <p style='color: #e0e7ff; margin: 0.5rem 0 0 0; font-size: 1.2rem; text-align: center;'>
            ?꾨Ц媛湲??몃젅?대뵫 ?쒖뒪???몃? ?ㅼ젙
        </p>
    </div>
    """, unsafe_allow_html=True)

def render_sidebar_navigation():
    """?ъ씠?쒕컮 ?ㅻ퉬寃뚯씠???뚮뜑留?""
    with st.sidebar:
        st.markdown("""
        <div style='background: #f8fafc; padding: 1rem; border-radius: 8px; margin-bottom: 1rem;'>
            <h3 style='color: #1e293b; margin: 0;'>?? 怨좉툒 湲곕뒫</h3>
            <p style='color: #64748b; margin: 0.5rem 0 0 0; font-size: 0.9rem;'>?꾨Ц媛 ?ㅼ젙 ?꾧뎄</p>
        </div>
        """, unsafe_allow_html=True)
        
        menu_options = {
            "dashboard": "?뱤 ?ㅼ젙 ??쒕낫??,
            "risk_management": "?썳截?由ъ뒪??愿由?,
            "algorithm_config": "?쭬 ?뚭퀬由ъ쬁 ?ㅼ젙",
            "automation": "?쨼 ?먮룞???ㅼ젙",
            "advanced_features": "??怨좉툒 湲곕뒫",
            "backup_restore": "?뮶 諛깆뾽 & 蹂듭썝",
            "validation": "???ㅼ젙 寃利?
        }
        
        selected = st.selectbox(
            "硫붾돱 ?좏깮",
            options=list(menu_options.keys()),
            format_func=lambda x: menu_options[x],
            key="advanced_menu"
        )
        
        return selected

def render_risk_management(config: AdvancedConfig):
    """由ъ뒪??愿由??ㅼ젙 ?뚮뜑留?""
    st.markdown("### ?썳截?由ъ뒪??愿由??ㅼ젙")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### ?먯떎 ?쒗븳")
        config.max_drawdown_percentage = st.slider(
            "理쒕? ?먯떎瑜?(%)",
            min_value=1.0,
            max_value=50.0,
            value=_coerce_number(config.max_drawdown_percentage, default=15.0, to_type=float),
            step=0.5,
            help="?ы듃?대━???꾩껜 理쒕? ?먯떎 ?덉슜移?
        )
        
        config.daily_loss_limit = st.slider(
            "?쇱씪 ?먯떎 ?쒕룄 (%)",
            min_value=0.5,
            max_value=20.0,
            value=_coerce_number(config.daily_loss_limit, default=5.0, to_type=float),
            step=0.1,
            help="?섎（ 理쒕? ?먯떎 ?덉슜移?
        )
        
        config.position_size_limit = st.number_input(
            "?ъ????ш린 ?쒕룄 ($)",
            min_value=1000.0,
            max_value=1000000.0,
            value=_coerce_number(config.position_size_limit, default=100000.0, to_type=float),
            step=1000.0,
            help="?⑥씪 ?ъ???理쒕? ?ш린"
        )
    
    with col2:
        st.markdown("#### ?ъ???愿由?)
        config.max_positions = st.slider(
            "理쒕? ?숈떆 ?ъ?????,
            min_value=1,
            max_value=20,
            value=_coerce_number(config.max_positions, default=5, to_type=int),
            help="?숈떆??蹂댁쑀?????덈뒗 理쒕? ?ъ?????
        )
        
        config.stop_loss_percentage = st.slider(
            "?먯젅留?鍮꾩쑉 (%)",
            min_value=0.5,
            max_value=10.0,
            value=_coerce_number(config.stop_loss_percentage, default=2.0, to_type=float),
            step=0.1,
            help="媛쒕퀎 ?ъ????먯젅留?湲곗?"
        )
        
        config.take_profit_percentage = st.slider(
            "?듭젅 鍮꾩쑉 (%)",
            min_value=1.0,
            max_value=20.0,
            value=_coerce_number(config.take_profit_percentage, default=6.0, to_type=float),
            step=0.1,
            help="媛쒕퀎 ?ъ????듭젅 湲곗?"
        )
    
    # ?꾪뿕???쒓컖??
    st.markdown("#### ?뱤 ?꾪뿕??遺꾩꽍")
    risk_score = calculate_risk_score(config)
    
    if risk_score <= 30:
        risk_color = "green"
        risk_level = "??쓬"
    elif risk_score <= 60:
        risk_color = "orange"
        risk_level = "蹂댄넻"
    else:
        risk_color = "red"
        risk_level = "?믪쓬"
    
    st.markdown(f"""
    <div style='padding: 1rem; border-radius: 8px; background: #{risk_color}20; border: 1px solid #{risk_color};'>
        <h4 style='color: {risk_color}; margin: 0;'>?꾪뿕?? {risk_level} ({risk_score}/100)</h4>
        <p style='margin: 0.5rem 0 0 0;'>?꾩옱 ?ㅼ젙???곕Ⅸ ?꾩껜?곸씤 ?꾪뿕???됯?</p>
    </div>
    """, unsafe_allow_html=True)

def render_algorithm_config(config: AdvancedConfig):
    """?뚭퀬由ъ쬁 ?ㅼ젙 ?뚮뜑留?""
    st.markdown("### ?쭬 ?뚭퀬由ъ쬁 ?ㅼ젙")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 湲곕낯 ?뚭퀬由ъ쬁")
        config.algorithm_type = st.selectbox(
            "?뚭퀬由ъ쬁 ???,
            options=["grid", "dca", "momentum", "mean_reversion"],
            index=["grid", "dca", "momentum", "mean_reversion"].index(config.algorithm_type),
            help="?ъ슜??嫄곕옒 ?뚭퀬由ъ쬁 ?좏깮"
        )
        
        if config.algorithm_type == "grid":
            config.grid_levels = st.slider(
                "洹몃━???덈꺼 ??,
                min_value=3,
                max_value=50,
                value=_coerce_number(config.grid_levels, default=10, to_type=int),
                help="洹몃━??嫄곕옒???덈꺼 媛쒖닔"
            )
            
            config.grid_spacing = st.slider(
                "洹몃━??媛꾧꺽 (%)",
                min_value=0.1,
                max_value=5.0,
                value=_coerce_number(config.grid_spacing, default=0.5, to_type=float),
                step=0.1,
                help="洹몃━??媛꾩쓽 媛寃?媛꾧꺽"
            )
    
    with col2:
        st.markdown("#### 怨좉툒 留ㅺ컻蹂??)
        config.rebalance_threshold = st.slider(
            "由щ갭?곗떛 ?꾧퀎媛?(%)",
            min_value=0.5,
            max_value=10.0,
            value=_coerce_number(config.rebalance_threshold, default=2.0, to_type=float),
            step=0.1,
            help="?ы듃?대━??由щ갭?곗떛 ?몃━嫄??꾧퀎媛?
        )
        
        config.momentum_factor = st.slider(
            "紐⑤찘? ?⑺꽣",
            min_value=0.5,
            max_value=3.0,
            value=_coerce_number(config.momentum_factor, default=1.2, to_type=float),
            step=0.1,
            help="紐⑤찘? 嫄곕옒 媛뺣룄 議곗젅"
        )
        
        config.volatility_adjustment = st.checkbox(
            "蹂?숈꽦 ?먮룞 議곗젙",
            value=config.volatility_adjustment,
            help="?쒖옣 蹂?숈꽦???곕Ⅸ ?먮룞 留ㅺ컻蹂??議곗젙"
        )

def render_automation_settings(config: AdvancedConfig):
    """?먮룞???ㅼ젙 ?뚮뜑留?""
    st.markdown("### ?쨼 ?먮룞???ㅼ젙")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 嫄곕옒 ?먮룞??)
        config.auto_trading_enabled = st.checkbox(
            "?먮룞 嫄곕옒 ?쒖꽦??,
            value=config.auto_trading_enabled,
            help="?좑툘 二쇱쓽: ?ㅼ젣 嫄곕옒媛 ?먮룞?쇰줈 ?ㅽ뻾?⑸땲??
        )
        
        if config.auto_trading_enabled:
            st.warning("?좑툘 ?먮룞 嫄곕옒媛 ?쒖꽦?붾릺???덉뒿?덈떎. ?좎쨷???ㅼ젙?섏꽭??")
        
        config.auto_rebalance = st.checkbox(
            "?먮룞 由щ갭?곗떛",
            value=config.auto_rebalance,
            help="?ы듃?대━???먮룞 洹좏삎 議곗젙"
        )
        
        config.emergency_stop_enabled = st.checkbox(
            "?묎툒 ?뺤? 湲곕뒫",
            value=config.emergency_stop_enabled,
            help="鍮꾩젙???곹솴 ???먮룞 嫄곕옒 以묐떒"
        )
    
    with col2:
        st.markdown("#### ?뚮┝ 諛?諛깆뾽")
        config.notification_enabled = st.checkbox(
            "?뚮┝ ?쒖꽦??,
            value=config.notification_enabled,
            help="以묒슂 ?대깽???뚮┝ ?꾩넚"
        )
        
        config.backup_frequency = st.selectbox(
            "諛깆뾽 二쇨린",
            options=["hourly", "daily", "weekly"],
            index=["hourly", "daily", "weekly"].index(config.backup_frequency),
            help="?ㅼ젙 ?먮룞 諛깆뾽 二쇨린"
        )

def render_advanced_features(config: AdvancedConfig):
    """怨좉툒 湲곕뒫 ?ㅼ젙 ?뚮뜑留?""
    st.markdown("### ??怨좉툒 湲곕뒫")
    
    st.markdown("#### ?쨼 AI 諛?癒몄떊?щ떇")
    config.machine_learning_enabled = st.checkbox(
        "癒몄떊?щ떇 ?덉륫 紐⑤뜽 ?ъ슜",
        value=config.machine_learning_enabled,
        help="AI 湲곕컲 ?쒖옣 ?덉륫 紐⑤뜽 ?쒖슜"
    )
    
    config.sentiment_analysis = st.checkbox(
        "?쒖옣 媛먯젙 遺꾩꽍",
        value=config.sentiment_analysis,
        help="?댁뒪 諛??뚯뀥誘몃뵒??媛먯젙 遺꾩꽍 ?쒖슜"
    )
    
    st.markdown("#### ?뱢 湲곗닠??吏??)
    available_indicators = ["RSI", "MACD", "EMA", "SMA", "Bollinger Bands", "Stochastic", "VWAP", "ADX"]
    config.technical_indicators = st.multiselect(
        "?ъ슜??湲곗닠??吏??,
        options=available_indicators,
        default=config.technical_indicators,
        help="嫄곕옒 寃곗젙???ъ슜??湲곗닠??吏???좏깮"
    )

def calculate_risk_score(config: AdvancedConfig) -> float:
    """?꾪뿕???먯닔 怨꾩궛"""
    score = 0
    
    # ?먯떎 ?쒕룄 湲곕컲 ?먯닔
    score += config.max_drawdown_percentage * 1.5
    score += config.daily_loss_limit * 2
    score += (config.stop_loss_percentage - 2) * 5
    
    # ?ъ???愿由?湲곕컲 ?먯닔
    score += config.max_positions * 2
    score += (config.position_size_limit / 10000) * 0.1
    
    # ?먮룞??湲곕컲 ?먯닔
    if config.auto_trading_enabled:
        score += 20
    if not config.emergency_stop_enabled:
        score += 15
    
    return min(100, max(0, score))

def main():
    """硫붿씤 ?⑥닔"""
    render_header()
    
    # ?ㅼ젙 愿由ъ옄 珥덇린??
    if 'settings_manager' not in st.session_state:
        st.session_state.settings_manager = AdvancedSettingsManager()
    
    # ?꾩옱 ?ㅼ젙 珥덇린??
    if 'current_advanced_config' not in st.session_state:
        st.session_state.current_advanced_config = AdvancedConfig()
    
    manager = st.session_state.settings_manager
    config = st.session_state.current_advanced_config
    
    # ?ъ씠?쒕컮 ?ㅻ퉬寃뚯씠??
    selected_menu = render_sidebar_navigation()
    
    # 硫붾돱蹂??뚮뜑留?
    if selected_menu == "dashboard":
        render_dashboard(manager, config)
    elif selected_menu == "risk_management":
        render_risk_management(config)
    elif selected_menu == "algorithm_config":
        render_algorithm_config(config)
    elif selected_menu == "automation":
        render_automation_settings(config)
    elif selected_menu == "advanced_features":
        render_advanced_features(config)
    elif selected_menu == "backup_restore":
        render_backup_restore(manager, config)
    elif selected_menu == "validation":
        render_validation(manager, config)
    
    # ?섎떒 ?≪뀡 踰꾪듉
    st.markdown("---")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("?뮶 ?ㅼ젙 ???, type="primary"):
            save_current_config(manager, config)
    
    with col2:
        if st.button("?뱚 ?ㅼ젙 遺덈윭?ㅺ린"):
            load_config_dialog(manager)
    
    with col3:
        if st.button("?봽 湲곕낯媛?蹂듭썝"):
            reset_to_default()
    
    with col4:
        if st.button("???ㅼ젙 寃利?):
            validate_current_config(manager, config)

def render_dashboard(manager: AdvancedSettingsManager, config: AdvancedConfig):
    """??쒕낫???뚮뜑留?""
    st.markdown("### ?뱤 ?ㅼ젙 ??쒕낫??)
    
    # ?꾩옱 ?ㅼ젙 ?붿빟
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("?꾪뿕??, f"{calculate_risk_score(config):.0f}/100")
    
    with col2:
        st.metric("理쒕? ?ъ???, config.max_positions)
    
    with col3:
        st.metric("?뚭퀬由ъ쬁", config.algorithm_type.upper())
    
    with col4:
        auto_status = "?쒖꽦?? if config.auto_trading_enabled else "鍮꾪솢?깊솕"
        st.metric("?먮룞 嫄곕옒", auto_status)
    
    # ?ㅼ젙 ?뚯씪 紐⑸줉
    st.markdown("#### ?뱚 ??λ맂 ?ㅼ젙")
    config_list = manager.get_config_list()
    
    if config_list:
        for config_name in config_list:
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.write(f"?뱞 {config_name}")
            with col2:
                if st.button("遺덈윭?ㅺ린", key=f"load_{config_name}"):
                    loaded_config = manager.load_config(config_name)
                    if loaded_config:
                        st.session_state.current_advanced_config = loaded_config
                        st.success(f"'{config_name}' ?ㅼ젙??遺덈윭?붿뒿?덈떎.")
                        st.rerun()
            with col3:
                if st.button("??젣", key=f"delete_{config_name}"):
                    # TODO: ??젣 ?뺤씤 ?ㅼ씠?쇰줈洹?
                    pass
    else:
        st.info("??λ맂 ?ㅼ젙???놁뒿?덈떎. ???ㅼ젙??留뚮뱾?대낫?몄슂.")

def render_backup_restore(manager: AdvancedSettingsManager, config: AdvancedConfig):
    """諛깆뾽 諛?蹂듭썝 ?뚮뜑留?""
    st.markdown("### ?뮶 諛깆뾽 & 蹂듭썝")
    
    st.markdown("#### ?뱾 ?대낫?닿린")
    if st.button("?꾩옱 ?ㅼ젙 JSON?쇰줈 ?대낫?닿린"):
        config_dict = asdict(config)
        st.download_button(
            label="?ㅼ슫濡쒕뱶",
            data=json.dumps(config_dict, indent=2, ensure_ascii=False),
            file_name=f"advanced_config_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
    
    st.markdown("#### ?뱿 媛?몄삤湲?)
    uploaded_file = st.file_uploader(
        "?ㅼ젙 ?뚯씪 ?낅줈??,
        type=['json'],
        help="?댁쟾???대낫??JSON ?ㅼ젙 ?뚯씪???좏깮?섏꽭??
    )
    
    if uploaded_file is not None:
        try:
            config_dict = json.load(uploaded_file)
            imported_config = AdvancedConfig(**config_dict)
            
            st.success("?ㅼ젙 ?뚯씪???깃났?곸쑝濡?媛?몄솕?듬땲??")
            if st.button("媛?몄삩 ?ㅼ젙 ?곸슜"):
                st.session_state.current_advanced_config = imported_config
                st.rerun()
                
        except Exception as e:
            st.error(f"?ㅼ젙 ?뚯씪 媛?몄삤湲??ㅽ뙣: {e}")

def render_validation(manager: AdvancedSettingsManager, config: AdvancedConfig):
    """?ㅼ젙 寃利??뚮뜑留?""
    st.markdown("### ???ㅼ젙 寃利?)
    
    errors = manager.validate_config(config)
    
    if not errors:
        st.success("??紐⑤뱺 ?ㅼ젙???좏슚?⑸땲??")
        
        # 異붽? ?덉쟾??寃??
        st.markdown("#### ?뵇 ?덉쟾??遺꾩꽍")
        risk_score = calculate_risk_score(config)
        
        if risk_score > 70:
            st.warning("?좑툘 ?믪? ?꾪뿕?꾧? 媛먯??섏뿀?듬땲?? ?ㅼ젙???ш??좏븯?몄슂.")
        elif risk_score > 40:
            st.info("?뱄툘 以묎컙 ?꾪뿕?꾩엯?덈떎. ?좎쨷???댁슜?섏꽭??")
        else:
            st.success("???덉쟾???꾪뿕 ?섏??낅땲??")
            
    else:
        st.error("???ㅼ젙???ㅻ쪟媛 ?덉뒿?덈떎:")
        for error in errors:
            st.write(f"??{error}")

def save_current_config(manager: AdvancedSettingsManager, config: AdvancedConfig):
    """?꾩옱 ?ㅼ젙 ???""
    config_name = st.text_input("?ㅼ젙 ?대쫫???낅젰?섏꽭??")
    
    if config_name:
        if manager.save_config(config, config_name):
            st.success(f"'{config_name}' ?ㅼ젙????λ릺?덉뒿?덈떎!")
        else:
            st.error("?ㅼ젙 ??μ뿉 ?ㅽ뙣?덉뒿?덈떎.")

def load_config_dialog(manager: AdvancedSettingsManager):
    """?ㅼ젙 遺덈윭?ㅺ린 ?ㅼ씠?쇰줈洹?""
    config_list = manager.get_config_list()
    
    if config_list:
        selected_config = st.selectbox("遺덈윭???ㅼ젙 ?좏깮:", config_list)
        
        if selected_config and st.button("遺덈윭?ㅺ린 ?ㅽ뻾"):
            loaded_config = manager.load_config(selected_config)
            if loaded_config:
                st.session_state.current_advanced_config = loaded_config
                st.success(f"'{selected_config}' ?ㅼ젙??遺덈윭?붿뒿?덈떎!")
                st.rerun()
    else:
        st.info("??λ맂 ?ㅼ젙???놁뒿?덈떎.")

def reset_to_default():
    """湲곕낯媛믪쑝濡?由ъ뀑"""
    if st.confirm("紐⑤뱺 ?ㅼ젙??湲곕낯媛믪쑝濡??섎룎由ъ떆寃좎뒿?덇퉴?"):
        st.session_state.current_advanced_config = AdvancedConfig()
        st.success("湲곕낯媛믪쑝濡?蹂듭썝?섏뿀?듬땲??")
        st.rerun()

def validate_current_config(manager: AdvancedSettingsManager, config: AdvancedConfig):
    """?꾩옱 ?ㅼ젙 寃利?""
    errors = manager.validate_config(config)
    
    if not errors:
        st.success("???꾩옱 ?ㅼ젙??紐⑤몢 ?좏슚?⑸땲??")
    else:
        st.error("???ㅼ젙 ?ㅻ쪟:")
        for error in errors:
            st.write(f"??{error}")

if __name__ == "__main__":
    main()

