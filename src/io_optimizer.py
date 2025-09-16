#!/usr/bin/env python3
"""
I/O ?묒뾽 理쒖쟻??紐⑤뱢
Optimized I/O Operations Module
"""

import asyncio
import aiofiles
import aiohttp
import json
import os
import pickle
import gzip
import sqlite3
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
import pandas as pd
import numpy as np
import logging
from functools import lru_cache
import time

logger = logging.getLogger(__name__)

class OptimizedFileIO:
    """理쒖쟻?붾맂 ?뚯씪 I/O ?대옒??""
    
    def __init__(self, use_compression: bool = True, use_async: bool = True):
        self.use_compression = use_compression
        self.use_async = use_async
        self.thread_pool = ThreadPoolExecutor(max_workers=4)
        
    async def read_json_async(self, file_path: str) -> Dict[str, Any]:
        """鍮꾨룞湲?JSON ?뚯씪 ?쎄린"""
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                content = await f.read()
                return json.loads(content)
        except Exception as e:
            logger.error(f"鍮꾨룞湲?JSON ?쎄린 ?ㅽ뙣 {file_path}: {e}")
            return {}
    
    async def write_json_async(self, data: Dict[str, Any], file_path: str):
        """鍮꾨룞湲?JSON ?뚯씪 ?곌린"""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            content = json.dumps(data, indent=2, ensure_ascii=False)
            async with aiofiles.open(file_path, 'w', encoding='utf-8') as f:
                await f.write(content)
        except Exception as e:
            logger.error(f"鍮꾨룞湲?JSON ?곌린 ?ㅽ뙣 {file_path}: {e}")
    
    def read_json_compressed(self, file_path: str) -> Dict[str, Any]:
        """?뺤텞??JSON ?뚯씪 ?쎄린"""
        try:
            if file_path.endswith('.gz'):
                with gzip.open(file_path, 'rt', encoding='utf-8') as f:
                    return json.load(f)
            else:
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"?뺤텞 JSON ?쎄린 ?ㅽ뙣 {file_path}: {e}")
            return {}
    
    def write_json_compressed(self, data: Dict[str, Any], file_path: str):
        """?뺤텞??JSON ?뚯씪 ?곌린"""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            if self.use_compression and not file_path.endswith('.gz'):
                file_path += '.gz'
            
            if file_path.endswith('.gz'):
                with gzip.open(file_path, 'wt', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
            else:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"?뺤텞 JSON ?곌린 ?ㅽ뙣 {file_path}: {e}")
    
    def read_pickle_optimized(self, file_path: str) -> Any:
        """理쒖쟻?붾맂 ?쇳겢 ?뚯씪 ?쎄린"""
        try:
            if file_path.endswith('.gz'):
                with gzip.open(file_path, 'rb') as f:
                    return pickle.load(f)
            else:
                with open(file_path, 'rb') as f:
                    return pickle.load(f)
        except Exception as e:
            logger.error(f"?쇳겢 ?쎄린 ?ㅽ뙣 {file_path}: {e}")
            return None
    
    def write_pickle_optimized(self, data: Any, file_path: str):
        """理쒖쟻?붾맂 ?쇳겢 ?뚯씪 ?곌린"""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            if self.use_compression and not file_path.endswith('.gz'):
                file_path += '.gz'
            
            if file_path.endswith('.gz'):
                with gzip.open(file_path, 'wb') as f:
                    pickle.dump(data, f, protocol=pickle.HIGHEST_PROTOCOL)
            else:
                with open(file_path, 'wb') as f:
                    pickle.dump(data, f, protocol=pickle.HIGHEST_PROTOCOL)
        except Exception as e:
            logger.error(f"?쇳겢 ?곌린 ?ㅽ뙣 {file_path}: {e}")

class DatabaseOptimizer:
    """?곗씠?곕쿋?댁뒪 ?묒뾽 理쒖쟻??""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.connection_pool = []
        self.pool_lock = threading.Lock()
        self._initialize_database()
    
    def _initialize_database(self):
        """?곗씠?곕쿋?댁뒪 珥덇린??諛?理쒖쟻??""
        try:
            with sqlite3.connect(self.db_path) as conn:
                # SQLite 理쒖쟻???ㅼ젙
                conn.execute("PRAGMA journal_mode = WAL")  # Write-Ahead Logging
                conn.execute("PRAGMA synchronous = NORMAL")  # ?깅뒫 ?μ긽
                conn.execute("PRAGMA cache_size = 10000")  # 罹먯떆 ?ш린 利앷?
                conn.execute("PRAGMA temp_store = memory")  # ?꾩떆 ??μ냼瑜?硫붾え由ъ뿉
                conn.execute("PRAGMA mmap_size = 268435456")  # 256MB 硫붾え由?留?
                conn.commit()
        except Exception as e:
            logger.error(f"?곗씠?곕쿋?댁뒪 珥덇린???ㅽ뙣: {e}")
    
    def get_connection(self) -> sqlite3.Connection:
        """?곌껐 ??먯꽌 ?곌껐 媛?몄삤湲?""
        with self.pool_lock:
            if self.connection_pool:
                return self.connection_pool.pop()
            else:
                return sqlite3.connect(self.db_path, check_same_thread=False)
    
    def return_connection(self, conn: sqlite3.Connection):
        """?곌껐???濡?諛섑솚"""
        with self.pool_lock:
            if len(self.connection_pool) < 5:  # 理쒕? 5媛??곌껐 ?좎?
                self.connection_pool.append(conn)
            else:
                conn.close()
    
    def execute_batch(self, query: str, data: List[tuple]):
        """諛곗튂 ?ㅽ뻾?쇰줈 ?깅뒫 ?μ긽"""
        conn = self.get_connection()
        try:
            conn.executemany(query, data)
            conn.commit()
        except Exception as e:
            logger.error(f"諛곗튂 ?ㅽ뻾 ?ㅽ뙣: {e}")
            conn.rollback()
        finally:
            self.return_connection(conn)

class NetworkOptimizer:
    """?ㅽ듃?뚰겕 ?붿껌 理쒖쟻??""
    
    def __init__(self, max_connections: int = 10, timeout: int = 30):
        self.max_connections = max_connections
        self.timeout = timeout
        self.session = None
        self.request_cache = {}
        self.cache_ttl = 300  # 5遺?罹먯떆
    
    async def __aenter__(self):
        connector = aiohttp.TCPConnector(
            limit=self.max_connections,
            limit_per_host=5,
            keepalive_timeout=60,
            enable_cleanup_closed=True
        )
        timeout = aiohttp.ClientTimeout(total=self.timeout)
        self.session = aiohttp.ClientSession(
            connector=connector,
            timeout=timeout
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    @lru_cache(maxsize=256)
    def _cache_key(self, url: str, params: str = None) -> str:
        """罹먯떆 ???앹꽦"""
        return f"{url}_{params}" if params else url
    
    async def get_cached(self, url: str, params: Dict = None) -> Optional[Dict]:
        """罹먯떆??GET ?붿껌"""
        cache_key = self._cache_key(url, str(params) if params else None)
        
        # 罹먯떆 ?뺤씤
        if cache_key in self.request_cache:
            cached_data, timestamp = self.request_cache[cache_key]
            if time.time() - timestamp < self.cache_ttl:
                return cached_data
        
        try:
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    self.request_cache[cache_key] = (data, time.time())
                    return data
                else:
                    logger.warning(f"HTTP {response.status} for {url}")
                    return None
        except Exception as e:
            logger.error(f"?ㅽ듃?뚰겕 ?붿껌 ?ㅽ뙣 {url}: {e}")
            return None
    
    async def post_optimized(self, url: str, data: Dict) -> Optional[Dict]:
        """理쒖쟻?붾맂 POST ?붿껌"""
        try:
            async with self.session.post(url, json=data) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    logger.warning(f"HTTP {response.status} for POST {url}")
                    return None
        except Exception as e:
            logger.error(f"POST ?붿껌 ?ㅽ뙣 {url}: {e}")
            return None

class DataFrameOptimizer:
    """Pandas DataFrame I/O 理쒖쟻??""
    
    @staticmethod
    def read_csv_optimized(file_path: str, **kwargs) -> pd.DataFrame:
        """理쒖쟻?붾맂 CSV ?쎄린"""
        try:
            # 硫붾え由??⑥쑉?곸씤 ?쎄린 ?듭뀡
            default_options = {
                'low_memory': False,
                'dtype_backend': 'pyarrow',  # Arrow 諛깆뿏???ъ슜
                'engine': 'pyarrow' if 'pyarrow' in str(pd.read_csv.__code__.co_names) else 'c'
            }
            default_options.update(kwargs)
            
            return pd.read_csv(file_path, **default_options)
        except Exception as e:
            logger.error(f"CSV ?쎄린 ?ㅽ뙣 {file_path}: {e}")
            return pd.DataFrame()
    
    @staticmethod
    def write_csv_optimized(df: pd.DataFrame, file_path: str, **kwargs):
        """理쒖쟻?붾맂 CSV ?곌린"""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # 硫붾え由??⑥쑉?곸씤 ?곌린 ?듭뀡
            default_options = {
                'index': False,
                'encoding': 'utf-8'
            }
            default_options.update(kwargs)
            
            df.to_csv(file_path, **default_options)
        except Exception as e:
            logger.error(f"CSV ?곌린 ?ㅽ뙣 {file_path}: {e}")
    
    @staticmethod
    def read_parquet_optimized(file_path: str, **kwargs) -> pd.DataFrame:
        """理쒖쟻?붾맂 Parquet ?쎄린"""
        try:
            return pd.read_parquet(file_path, **kwargs)
        except Exception as e:
            logger.error(f"Parquet ?쎄린 ?ㅽ뙣 {file_path}: {e}")
            return pd.DataFrame()
    
    @staticmethod
    def write_parquet_optimized(df: pd.DataFrame, file_path: str, **kwargs):
        """理쒖쟻?붾맂 Parquet ?곌린"""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # ?뺤텞 諛?理쒖쟻???듭뀡
            default_options = {
                'compression': 'snappy',
                'index': False
            }
            default_options.update(kwargs)
            
            df.to_parquet(file_path, **default_options)
        except Exception as e:
            logger.error(f"Parquet ?곌린 ?ㅽ뙣 {file_path}: {e}")

class CacheManager:
    """罹먯떆 愿由?理쒖쟻??""
    
    def __init__(self, cache_dir: str = "caches", max_size_mb: int = 500):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.max_size_bytes = max_size_mb * 1024 * 1024
        self.file_io = OptimizedFileIO()
    
    def get_cache_size(self) -> int:
        """罹먯떆 ?붾젆?좊━ ?ш린 怨꾩궛"""
        total_size = 0
        for file_path in self.cache_dir.rglob('*'):
            if file_path.is_file():
                total_size += file_path.stat().st_size
        return total_size
    
    def cleanup_old_cache(self, max_age_hours: int = 24):
        """?ㅻ옒??罹먯떆 ?뚯씪 ?뺣━"""
        current_time = time.time()
        removed_count = 0
        
        for file_path in self.cache_dir.rglob('*'):
            if file_path.is_file():
                file_age = current_time - file_path.stat().st_mtime
                if file_age > max_age_hours * 3600:
                    try:
                        file_path.unlink()
                        removed_count += 1
                    except Exception as e:
                        logger.error(f"罹먯떆 ?뚯씪 ??젣 ?ㅽ뙣 {file_path}: {e}")
        
        logger.info(f"?ㅻ옒??罹먯떆 ?뚯씪 {removed_count}媛??뺣━ ?꾨즺")
    
    def cleanup_large_cache(self):
        """?ш린媛 ??罹먯떆 ?뺣━"""
        current_size = self.get_cache_size()
        
        if current_size > self.max_size_bytes:
            # ?뚯씪??留덉?留??묎렐 ?쒓컙 ?쒖쑝濡??뺣젹
            files = [(f, f.stat().st_atime) for f in self.cache_dir.rglob('*') if f.is_file()]
            files.sort(key=lambda x: x[1])  # ?ㅻ옒???뚯씪遺??
            
            removed_size = 0
            target_size = self.max_size_bytes * 0.8  # 80%源뚯? 以꾩씠湲?
            
            for file_path, _ in files:
                if current_size - removed_size <= target_size:
                    break
                
                try:
                    file_size = file_path.stat().st_size
                    file_path.unlink()
                    removed_size += file_size
                except Exception as e:
                    logger.error(f"罹먯떆 ?뚯씪 ??젣 ?ㅽ뙣 {file_path}: {e}")
            
            logger.info(f"??⑸웾 罹먯떆 ?뺣━: {removed_size/1024/1024:.1f}MB ?쒓굅")

# ?꾩뿭 I/O 理쒖쟻???몄뒪?댁뒪
global_file_io = OptimizedFileIO()
global_cache_manager = CacheManager()

async def optimize_io_operations():
    """I/O ?묒뾽 ?꾩껜 理쒖쟻??""
    logger.info("I/O ?묒뾽 理쒖쟻???쒖옉...")
    
    try:
        # 罹먯떆 ?뺣━
        global_cache_manager.cleanup_old_cache()
        global_cache_manager.cleanup_large_cache()
        
        logger.info("I/O ?묒뾽 理쒖쟻???꾨즺")
        
    except Exception as e:
        logger.error(f"I/O 理쒖쟻???ㅽ뙣: {e}")

if __name__ == "__main__":
    # ?뚯뒪???ㅽ뻾
    asyncio.run(optimize_io_operations())
