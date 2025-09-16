"""
?щ낵 愿由?諛?寃???쒖뒪??
Symbol Management and Search System
"""

import streamlit as st
import requests
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd

class SymbolManager:
    def __init__(self):
        self.cache_file = Path("configs/symbol_cache.json")
        self.favorites_file = Path("configs/favorite_symbols.json")
        self.cache_duration = timedelta(hours=1)  # 1?쒓컙 罹먯떆
        
        # ?붾젆?좊━ ?앹꽦
        self.cache_file.parent.mkdir(exist_ok=True)
        
    def fetch_okx_symbols(self, trading_type="futures"):
        """OKX?먯꽌 ?щ낵 紐⑸줉 媛?몄삤湲?""
        try:
            if trading_type == "futures":
                url = "https://www.okx.com/api/v5/public/instruments?instType=SWAP"
            else:  # spot
                url = "https://www.okx.com/api/v5/public/instruments?instType=SPOT"
            
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            symbols = []
            
            if data.get('code') == '0' and 'data' in data:
                for item in data['data']:
                    inst_id = item.get('instId', '')
                    base_ccy = item.get('baseCcy', '')
                    quote_ccy = item.get('quoteCcy', '')
                    
                    # USDT ?섏뼱留??꾪꽣留?
                    if trading_type == "futures" and '-USDT-SWAP' in inst_id:
                        symbols.append({
                            'symbol': inst_id,
                            'base': base_ccy,
                            'quote': quote_ccy,
                            'display': f"{base_ccy}/USDT (Futures)",
                            'trading_type': 'futures'
                        })
                    elif trading_type == "spot" and '-USDT' in inst_id and '-SWAP' not in inst_id:
                        symbols.append({
                            'symbol': inst_id,
                            'base': base_ccy,
                            'quote': quote_ccy,
                            'display': f"{base_ccy}/USDT (Spot)",
                            'trading_type': 'spot'
                        })
            
            return symbols
            
        except Exception as e:
            st.error(f"OKX ?щ낵 議고쉶 ?ㅽ뙣: {str(e)}")
            return []
    
    def get_cached_symbols(self, trading_type="futures"):
        """罹먯떆???щ낵 紐⑸줉 媛?몄삤湲?""
        try:
            if not self.cache_file.exists():
                return None
                
            with open(self.cache_file, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
            
            cache_time = datetime.fromisoformat(cache_data.get('timestamp', ''))
            if datetime.now() - cache_time > self.cache_duration:
                return None
                
            return cache_data.get(trading_type, [])
            
        except Exception:
            return None
    
    def save_symbols_cache(self, symbols_futures, symbols_spot):
        """?щ낵 紐⑸줉 罹먯떆 ???""
        try:
            cache_data = {
                'timestamp': datetime.now().isoformat(),
                'futures': symbols_futures,
                'spot': symbols_spot
            }
            
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            st.error(f"罹먯떆 ????ㅽ뙣: {str(e)}")
    
    def get_symbols(self, trading_type="futures", force_refresh=False):
        """?щ낵 紐⑸줉 媛?몄삤湲?(罹먯떆 ?곗꽑)"""
        if not force_refresh:
            cached_symbols = self.get_cached_symbols(trading_type)
            if cached_symbols:
                return cached_symbols
        
        # 罹먯떆媛 ?녾굅??留뚮즺??寃쎌슦 API ?몄텧
        with st.spinner(f"OKX?먯꽌 {trading_type} ?щ낵 紐⑸줉??媛?몄삤??以?.."):
            symbols = self.fetch_okx_symbols(trading_type)
            
            if symbols:
                # 罹먯떆 ?낅뜲?댄듃 (?묒そ ???紐⑤몢 媛?몄??????
                if trading_type == "futures":
                    spot_symbols = self.get_cached_symbols("spot") or self.fetch_okx_symbols("spot")
                    self.save_symbols_cache(symbols, spot_symbols)
                else:
                    futures_symbols = self.get_cached_symbols("futures") or self.fetch_okx_symbols("futures")
                    self.save_symbols_cache(futures_symbols, symbols)
            
            return symbols
    
    def search_symbols(self, query, symbols, limit=20):
        """?щ낵 寃??""
        if not query:
            return symbols[:limit]
        
        query = query.upper()
        filtered = []
        
        for symbol in symbols:
            base = symbol['base'].upper()
            symbol_name = symbol['symbol'].upper()
            
            # ?뺥솗??留ㅼ튂 ?곗꽑
            if base == query:
                filtered.insert(0, symbol)
            elif base.startswith(query):
                filtered.append(symbol)
            elif query in symbol_name:
                filtered.append(symbol)
        
        return filtered[:limit]
    
    def load_favorites(self):
        """利먭꺼李얘린 紐⑸줉 遺덈윭?ㅺ린"""
        try:
            if self.favorites_file.exists():
                with open(self.favorites_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return []
        except Exception:
            return []
    
    def save_favorites(self, favorites):
        """利먭꺼李얘린 紐⑸줉 ???""
        try:
            with open(self.favorites_file, 'w', encoding='utf-8') as f:
                json.dump(favorites, f, indent=2, ensure_ascii=False)
        except Exception as e:
            st.error(f"利먭꺼李얘린 ????ㅽ뙣: {str(e)}")
    
    def add_to_favorites(self, symbol_data):
        """利먭꺼李얘린??異붽?"""
        favorites = self.load_favorites()
        
        # 以묐났 ?뺤씤
        for fav in favorites:
            if fav['symbol'] == symbol_data['symbol']:
                return False
        
        favorites.append({
            **symbol_data,
            'added_at': datetime.now().isoformat()
        })
        
        self.save_favorites(favorites)
        return True
    
    def remove_from_favorites(self, symbol):
        """利먭꺼李얘린?먯꽌 ?쒓굅"""
        favorites = self.load_favorites()
        favorites = [fav for fav in favorites if fav['symbol'] != symbol]
        self.save_favorites(favorites)
    
    def is_favorite(self, symbol):
        """利먭꺼李얘린 ?щ? ?뺤씤"""
        favorites = self.load_favorites()
        return any(fav['symbol'] == symbol for fav in favorites)

def render_symbol_selector(key_prefix="", default_trading_type="futures", default_symbol="BTC-USDT-SWAP"):
    """?щ낵 ?좏깮湲??뚮뜑留?""
    symbol_manager = SymbolManager()
    
    st.subheader("?뵇 嫄곕옒 ?щ낵 ?좏깮")
    
    # 嫄곕옒 ????좏깮
    col1, col2 = st.columns([1, 1])
    
    with col1:
        trading_type = st.selectbox(
            "嫄곕옒 ???,
            options=["futures", "spot"],
            index=0 if default_trading_type == "futures" else 1,
            format_func=lambda x: "?좊Ъ (Futures)" if x == "futures" else "?꾨Ъ (Spot)",
            key=f"{key_prefix}_trading_type"
        )
    
    with col2:
        force_refresh = st.button("?봽 ?щ낵 紐⑸줉 ?덈줈怨좎묠", key=f"{key_prefix}_refresh")
    
    # 利먭꺼李얘린 ??낵 寃????
    tab1, tab2, tab3 = st.tabs(["狩?利먭꺼李얘린", "?뵇 ?щ낵 寃??, "?숋툘 愿由?])
    
    selected_symbol = None
    
    with tab1:
        favorites = symbol_manager.load_favorites()
        trading_favorites = [fav for fav in favorites if fav['trading_type'] == trading_type]
        
        if trading_favorites:
            # 利먭꺼李얘린 ?듦퀎 ?쒖떆
            st.markdown(f"### 狩?利먭꺼李얘린 ({len(trading_favorites)}媛?")
            
            # 硫붿씠? 肄붿씤怨??뚰듃肄붿씤 遺꾨쪟
            major_coins = ['BTC', 'ETH', 'BNB', 'XRP', 'ADA', 'SOL', 'DOT', 'MATIC', 'AVAX', 'LINK']
            major_favorites = [fav for fav in trading_favorites if fav['base'] in major_coins]
            alt_favorites = [fav for fav in trading_favorites if fav['base'] not in major_coins]
            
            # 理쒓렐 異붽????쒖쑝濡??뺣젹
            trading_favorites.sort(key=lambda x: x.get('added_at', ''), reverse=True)
            
            if major_favorites:
                st.markdown("#### ?뵦 硫붿씠? 肄붿씤")
                cols = st.columns(2)
                for i, fav in enumerate(major_favorites):
                    with cols[i % 2]:
                        # ?щ낵 ?뺣낫 誘몃━ ?쒖떆
                        symbol_display = fav['symbol'].replace('-USDT-SWAP', '').replace('-USDT', '')
                        trading_type_kr = "?좊Ъ" if fav['trading_type'] == "futures" else "?꾨Ъ"
                        
                        # ?뺤옣??移대뱶 ?ㅽ??쇰줈 利먭꺼李얘린 ?쒖떆
                        with st.container():
                            st.markdown(f"""
                            <div style="
                                border: 2px solid #1f77b4;
                                border-radius: 12px;
                                padding: 18px;
                                margin: 10px 0;
                                background: linear-gradient(135deg, #f0f8ff, #e6f3ff);
                                box-shadow: 0 4px 12px rgba(31, 119, 180, 0.15);
                            ">
                                <div style="text-align: center;">
                                    <h1 style="color: #1f77b4; margin: 0; font-weight: bold; font-size: 2.5em;">
                                        {fav['base']}
                                    </h1>
                                    <h3 style="margin: 8px 0; color: #333; font-size: 1.4em;">
                                        ?뱤 {symbol_display}
                                    </h3>
                                    <p style="margin: 8px 0; color: #666; font-size: 1.1em; font-weight: 500;">
                                        ?뮦 {trading_type_kr} 嫄곕옒 ??USDT ?섏뼱
                                    </p>
                                    <p style="margin: 5px 0; color: #888; font-size: 0.9em;">
                                        ?꾩껜 ?щ낵: {fav['symbol']}
                                    </p>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            col_select, col_remove = st.columns([4, 1])
                            with col_select:
                                if st.button(
                                    f"?뱢 {fav['base']}/USDT ?좏깮",
                                    key=f"{key_prefix}_fav_major_{fav['symbol']}",
                                    use_container_width=True,
                                    type="primary"
                                ):
                                    selected_symbol = fav['symbol']
                            
                            with col_remove:
                                if st.button("??, key=f"{key_prefix}_remove_major_{fav['symbol']}", help="利먭꺼李얘린?먯꽌 ?쒓굅"):
                                    symbol_manager.remove_from_favorites(fav['symbol'])
                                    st.rerun()
            
            if alt_favorites:
                st.markdown("#### ?? ?뚰듃肄붿씤")
                cols = st.columns(3)
                for i, fav in enumerate(alt_favorites):
                    with cols[i % 3]:
                        # ?щ낵 ?뺣낫 誘몃━ ?쒖떆
                        symbol_display = fav['symbol'].replace('-USDT-SWAP', '').replace('-USDT', '')
                        trading_type_kr = "?좊Ъ" if fav['trading_type'] == "futures" else "?꾨Ъ"
                        
                        # 而댄뙥?명븳 移대뱶 ?ㅽ???
                        with st.container():
                            st.markdown(f"""
                            <div style="
                                border: 2px solid #28a745;
                                border-radius: 12px;
                                padding: 15px;
                                margin: 8px 0;
                                background: linear-gradient(135deg, #f8fff8, #e6ffe6);
                                box-shadow: 0 2px 8px rgba(40, 167, 69, 0.12);
                            ">
                                <div style="text-align: center;">
                                    <h2 style="color: #28a745; margin: 0; font-weight: bold; font-size: 2em;">
                                        {fav['base']}
                                    </h2>
                                    <h4 style="margin: 5px 0; color: #333; font-size: 1.2em;">
                                        ?뱤 {symbol_display}
                                    </h4>
                                    <p style="margin: 5px 0; color: #666; font-size: 1em;">
                                        ?뮦 {trading_type_kr} ??USDT
                                    </p>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            col_select, col_remove = st.columns([3, 1])
                            with col_select:
                                if st.button(
                                    f"?뱤 {fav['base']} ?좏깮",
                                    key=f"{key_prefix}_fav_alt_{fav['symbol']}",
                                    use_container_width=True,
                                    help=f"{fav['symbol']} - {trading_type_kr} 嫄곕옒"
                                ):
                                    selected_symbol = fav['symbol']
                            
                            with col_remove:
                                if st.button("??, key=f"{key_prefix}_remove_alt_{fav['symbol']}", help="?쒓굅"):
                                    symbol_manager.remove_from_favorites(fav['symbol'])
                                    st.rerun()
            
            # 理쒓렐 異붽?????ぉ ?쒖떆
            if len(trading_favorites) > 3:
                st.markdown("#### 占?理쒓렐 異붽?")
                recent_favorites = trading_favorites[:3]
                
                for fav in recent_favorites:
                    # ?щ낵 ?뺣낫 誘몃━ ?쒖떆
                    symbol_display = fav['symbol'].replace('-USDT-SWAP', '').replace('-USDT', '')
                    trading_type_kr = "?좊Ъ" if fav['trading_type'] == "futures" else "?꾨Ъ"
                    
                    col_info, col_select, col_remove = st.columns([4, 2, 1])
                    
                    with col_info:
                        added_date = ""
                        if 'added_at' in fav:
                            try:
                                added_dt = datetime.fromisoformat(fav['added_at'].replace('Z', '+00:00'))
                                added_date = added_dt.strftime('%m/%d %H:%M')
                            except:
                                added_date = "理쒓렐"
                        
                        st.markdown(f"""
                        <div style="
                            padding: 12px;
                            border-left: 4px solid #6c757d;
                            background: #f8f9fa;
                            margin: 8px 0;
                            border-radius: 8px;
                        ">
                            <h3 style="margin: 0; color: #495057; font-size: 1.6em;">
                                ?뮥 {fav['base']}/USDT
                            </h3>
                            <h5 style="margin: 5px 0; color: #6c757d; font-size: 1.1em;">
                                ?뱤 {symbol_display} ??{trading_type_kr} 嫄곕옒
                            </h5>
                            <small style="color: #868e96; font-size: 0.9em;">
                                ?븩 異붽?: {added_date}
                            </small>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    with col_select:
                        if st.button(
                            f"?뱢 ?좏깮",
                            key=f"{key_prefix}_fav_recent_{fav['symbol']}",
                            use_container_width=True,
                            help=f"{fav['symbol']} ?좏깮"
                        ):
                            selected_symbol = fav['symbol']
                    
                    with col_remove:
                        if st.button("??, key=f"{key_prefix}_remove_recent_{fav['symbol']}", help="?쒓굅"):
                            symbol_manager.remove_from_favorites(fav['symbol'])
                            st.rerun()
                    
                    st.markdown("---")
        else:
            st.markdown(f"""
            <div style="
                text-align: center;
                padding: 30px;
                border: 2px dashed #ccc;
                border-radius: 10px;
                background: #f9f9f9;
                margin: 20px 0;
            ">
                <h3 style="color: #666;">狩?利먭꺼李얘린媛 鍮꾩뼱?덉뒿?덈떎</h3>
                <p style="color: #888;">
                    {trading_type.title()} 嫄곕옒?먯꽌 ?먯＜ ?ъ슜?섎뒗 ?щ낵??br>
                    <strong>寃????/strong>?먯꽌 狩?踰꾪듉???대┃?섏뿬 異붽??대낫?몄슂!
                </p>
            </div>
            """, unsafe_allow_html=True)
    
    with tab2:
        # 寃?됱갹
        col_search, col_stats = st.columns([3, 1])
        
        with col_search:
            search_query = st.text_input(
                "?щ낵 寃??(?? BTC, ETH, SOL)",
                placeholder="寃?됲븷 ?щ낵???낅젰?섏꽭??..",
                key=f"{key_prefix}_search"
            )
        
        with col_stats:
            favorites_count = len(symbol_manager.load_favorites())
            st.metric("利먭꺼李얘린", favorites_count, help="?꾩껜 利먭꺼李얘린 媛쒖닔")
        
        # ?щ낵 紐⑸줉 媛?몄삤湲?
        symbols = symbol_manager.get_symbols(trading_type, force_refresh)
        
        if symbols:
            # 寃???꾪꽣留?
            filtered_symbols = symbol_manager.search_symbols(search_query, symbols)
            
            st.markdown(f"**?뵇 寃??寃곌낵: {len(filtered_symbols)}媛?* (?꾩껜 {len(symbols)}媛?")
            
            # ?멸린 ?щ낵 鍮좊Ⅸ ?좏깮 (寃?됱뼱媛 ?놁쓣 ?뚮쭔 ?쒖떆)
            if not search_query.strip():
                st.markdown("#### ?뵦 ?멸린 ?щ낵")
                popular_symbols = ['BTC', 'ETH', 'BNB', 'XRP', 'ADA', 'SOL']
                popular_filtered = [s for s in filtered_symbols if s['base'] in popular_symbols]
                
                if popular_filtered:
                    cols = st.columns(6)
                    for i, symbol in enumerate(popular_filtered[:6]):
                        with cols[i]:
                            is_fav = symbol_manager.is_favorite(symbol['symbol'])
                            fav_icon = "狩? if is_fav else "??
                            
                            if st.button(
                                f"{fav_icon} {symbol['base']}",
                                key=f"{key_prefix}_popular_{symbol['symbol']}",
                                use_container_width=True,
                                help=f"{symbol['display']}"
                            ):
                                selected_symbol = symbol['symbol']
                
                st.markdown("---")
            
            # ?щ낵 紐⑸줉???섏씠吏?ㅼ씠?섏쑝濡??쒖떆
            items_per_page = 20
            total_pages = (len(filtered_symbols) - 1) // items_per_page + 1
            
            if total_pages > 1:
                page = st.selectbox(
                    "?섏씠吏 ?좏깮",
                    range(1, total_pages + 1),
                    format_func=lambda x: f"?섏씠吏 {x} / {total_pages}",
                    key=f"{key_prefix}_page"
                )
                start_idx = (page - 1) * items_per_page
                end_idx = start_idx + items_per_page
                page_symbols = filtered_symbols[start_idx:end_idx]
            else:
                page_symbols = filtered_symbols[:items_per_page]
            
            # ?щ낵 紐⑸줉 ?쒖떆 (媛쒖꽑??移대뱶 ?뺥깭)
            for symbol in page_symbols:
                with st.container():
                    is_fav = symbol_manager.is_favorite(symbol['symbol'])
                    
                    # 利먭꺼李얘린 ?곹깭???곕Ⅸ ?ㅽ??쇰쭅
                    border_color = "#ffd700" if is_fav else "#ddd"
                    bg_color = "#fffef0" if is_fav else "#ffffff"
                    
                    st.markdown(f"""
                    <div style="
                        border: 2px solid {border_color};
                        border-radius: 8px;
                        padding: 10px;
                        margin: 5px 0;
                        background: {bg_color};
                    ">
                    </div>
                    """, unsafe_allow_html=True)
                    
                    col_select, col_info, col_fav = st.columns([2, 2, 1])
                    
                    with col_select:
                        if st.button(
                            f"?뱤 {symbol['base']}/USDT",
                            key=f"{key_prefix}_select_{symbol['symbol']}",
                            use_container_width=True
                        ):
                            selected_symbol = symbol['symbol']
                    
                    with col_info:
                        trading_type_display = "?좊Ъ" if symbol['trading_type'] == "futures" else "?꾨Ъ"
                        st.markdown(f"**{trading_type_display}** ??{symbol['display']}")
                    
                    with col_fav:
                        fav_icon = "狩??쒓굅" if is_fav else "??異붽?"
                        fav_color = "secondary" if is_fav else "primary"
                        
                        if st.button(
                            fav_icon, 
                            key=f"{key_prefix}_toggle_fav_{symbol['symbol']}",
                            type=fav_color,
                            use_container_width=True
                        ):
                            if is_fav:
                                symbol_manager.remove_from_favorites(symbol['symbol'])
                                st.success(f"'{symbol['base']}' 利먭꺼李얘린?먯꽌 ?쒓굅??")
                            else:
                                if symbol_manager.add_to_favorites(symbol):
                                    st.success(f"'{symbol['base']}' 利먭꺼李얘린??異붽???")
                                else:
                                    st.warning("?대? 利먭꺼李얘린??異붽????щ낵?낅땲??")
                            st.rerun()
        else:
            st.markdown(f"""
            <div style="
                text-align: center;
                padding: 30px;
                border: 2px solid #ff6b6b;
                border-radius: 10px;
                background: #fff5f5;
                margin: 20px 0;
            ">
                <h3 style="color: #d63031;">?슟 ?щ낵 紐⑸줉??遺덈윭?????놁뒿?덈떎</h3>
                <p style="color: #636e72;">
                    ?ㅽ듃?뚰겕 ?곌껐???뺤씤?섍퀬 <strong>?덈줈怨좎묠</strong> 踰꾪듉???대┃?댁＜?몄슂.
                </p>
            </div>
            """, unsafe_allow_html=True)
    
    with tab3:
        st.markdown("### ?숋툘 利먭꺼李얘린 愿由?)
        
        # 利먭꺼李얘린 ?듦퀎
        all_favorites = symbol_manager.load_favorites()
        futures_count = len([f for f in all_favorites if f['trading_type'] == 'futures'])
        spot_count = len([f for f in all_favorites if f['trading_type'] == 'spot'])
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("?꾩껜 利먭꺼李얘린", len(all_favorites))
        with col2:
            st.metric("?좊Ъ ?щ낵", futures_count)
        with col3:
            st.metric("?꾨Ъ ?щ낵", spot_count)
        
        st.markdown("---")
        
        # 利먭꺼李얘린 ?꾩껜 紐⑸줉
        if all_favorites:
            st.markdown("#### ?뱥 利먭꺼李얘린 ?꾩껜 紐⑸줉")
            
            # ?곗씠?고봽?덉엫?쇰줈 ?쒖떆
            df_data = []
            for fav in all_favorites:
                added_date = "N/A"
                if 'added_at' in fav:
                    try:
                        added_dt = datetime.fromisoformat(fav['added_at'].replace('Z', '+00:00'))
                        added_date = added_dt.strftime('%Y-%m-%d %H:%M')
                    except:
                        added_date = "N/A"
                
                df_data.append({
                    '?щ낵': fav['base'],
                    '?꾩껜紐?: fav['symbol'],
                    '???: fav['trading_type'].title(),
                    '異붽???: added_date
                })
            
            df = pd.DataFrame(df_data)
            st.dataframe(df, use_container_width=True)
            
            # ?쇨큵 ?묒뾽
            st.markdown("#### ?썱截??쇨큵 ?묒뾽")
            
            col_clear, col_export, col_import = st.columns(3)
            
            with col_clear:
                if st.button("?뿊截??꾩껜 ??젣", type="secondary", use_container_width=True):
                    if st.session_state.get(f'{key_prefix}_confirm_clear'):
                        symbol_manager.save_favorites([])
                        st.success("紐⑤뱺 利먭꺼李얘린媛 ??젣?섏뿀?듬땲??")
                        st.session_state[f'{key_prefix}_confirm_clear'] = False
                        st.rerun()
                    else:
                        st.session_state[f'{key_prefix}_confirm_clear'] = True
                        st.warning("?ㅼ떆 ?대┃?섏뿬 ?뺤씤?섏꽭??")
            
            with col_export:
                if st.button("?뱾 ?대낫?닿린", use_container_width=True):
                    favorites_json = json.dumps(all_favorites, indent=2, ensure_ascii=False)
                    st.download_button(
                        label="?뱿 JSON ?뚯씪 ?ㅼ슫濡쒕뱶",
                        data=favorites_json,
                        file_name=f"passivbot_favorites_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json",
                        key=f"{key_prefix}_download"
                    )
            
            with col_import:
                uploaded_file = st.file_uploader(
                    "?뱚 JSON ?뚯씪 ?낅줈??,
                    type=['json'],
                    key=f"{key_prefix}_upload",
                    help="?댁쟾???대낫??利먭꺼李얘린 JSON ?뚯씪???좏깮?섏꽭??
                )
                
                if uploaded_file is not None:
                    try:
                        imported_favorites = json.load(uploaded_file)
                        
                        # 湲곗〈 利먭꺼李얘린? 蹂묓빀
                        existing_symbols = {fav['symbol'] for fav in all_favorites}
                        new_favorites = [fav for fav in imported_favorites if fav['symbol'] not in existing_symbols]
                        
                        if new_favorites:
                            combined_favorites = all_favorites + new_favorites
                            symbol_manager.save_favorites(combined_favorites)
                            st.success(f"{len(new_favorites)}媛쒖쓽 ?덈줈??利먭꺼李얘린媛 異붽??섏뿀?듬땲??")
                            st.rerun()
                        else:
                            st.info("媛?몄삱 ?덈줈??利먭꺼李얘린媛 ?놁뒿?덈떎.")
                    
                    except Exception as e:
                        st.error(f"?뚯씪 媛?몄삤湲??ㅽ뙣: {str(e)}")
        
        else:
            st.info("愿由ы븷 利먭꺼李얘린媛 ?놁뒿?덈떎. 寃????뿉???щ낵??利먭꺼李얘린??異붽??대낫?몄슂!")
    
    # ?좏깮???щ낵 ?쒖떆
    if selected_symbol:
        st.success(f"???좏깮???щ낵: **{selected_symbol}**")
        return selected_symbol, trading_type
    
    # 湲곕낯媛?諛섑솚
    return default_symbol, trading_type

if __name__ == "__main__":
    # ?뚯뒪?몄슜 ?ㅽ깲?쒖뼹濡??ㅽ뻾
    st.set_page_config(page_title="?щ낵 愿由?, layout="wide")
    st.title("?뵇 ?щ낵 愿由??쒖뒪??)
    
    selected_symbol, trading_type = render_symbol_selector()
    
    if selected_symbol:
        st.write(f"**?좏깮???щ낵:** {selected_symbol}")
        st.write(f"**嫄곕옒 ???** {trading_type}")

