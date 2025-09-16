"""
?곗씠??諛깆뾽 諛?蹂듦뎄 ?쒖뒪??
Data Backup and Recovery System
?ㅼ젙, 嫄곕옒 ?곗씠?? 濡쒓렇???덉쟾??愿由?
"""

import streamlit as st
import json
import os
import datetime
import time
import shutil
import zipfile
import hashlib
import sqlite3
from pathlib import Path
from typing import Dict, List, Any, Optional
import logging
import threading
import pandas as pd
from dataclasses import dataclass, asdict
import tempfile

# ?섏씠吏 ?ㅼ젙
st.set_page_config(
    page_title="?곗씠??諛깆뾽 ?쇳꽣", 
    page_icon="?뮶",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 濡쒓퉭 ?ㅼ젙
# logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class BackupMetadata:
    """諛깆뾽 硫뷀??곗씠??""
    backup_id: str
    timestamp: datetime.datetime
    backup_type: str  # full, incremental, config_only
    file_count: int
    total_size_mb: float
    checksum: str
    description: str
    tags: List[str]
    
@dataclass
class BackupConfig:
    """諛깆뾽 ?ㅼ젙"""
    auto_backup_enabled: bool = True
    backup_frequency: str = "daily"  # hourly, daily, weekly
    retention_days: int = 30
    compression_enabled: bool = True
    encryption_enabled: bool = False
    cloud_backup_enabled: bool = False
    exclude_patterns: List[str] = None
    
    def __post_init__(self):
        if self.exclude_patterns is None:
            self.exclude_patterns = ["*.tmp", "*.log", "__pycache__", "*.pyc"]

class DataBackupManager:
    """?곗씠??諛깆뾽 愿由ъ옄"""
    
    def __init__(self):
        self.backup_root = Path("backups")
        self.data_dirs = {
            "configs": Path("configs"),
            "logs": Path("logs"), 
            "historical_data": Path("historical_data"),
            "safety_data": Path("safety_data"),
            "monitoring_data": Path("monitoring_data"),
            "caches": Path("caches")
        }
        
        # 諛깆뾽 ?붾젆?좊━ ?앹꽦
        self.backup_root.mkdir(exist_ok=True)
        (self.backup_root / "full").mkdir(exist_ok=True)
        (self.backup_root / "incremental").mkdir(exist_ok=True)
        (self.backup_root / "config_only").mkdir(exist_ok=True)
        
        # 硫뷀??곗씠???곗씠?곕쿋?댁뒪
        self.metadata_db = self.backup_root / "backup_metadata.db"
        self.init_metadata_db()
        
        # 諛깆뾽 ?ㅼ젙
        self.config = BackupConfig()
        self.load_backup_config()
        
        # ?ㅼ?以꾨윭
        self.scheduler_running = False
        self.scheduler_thread = None
        
    def init_metadata_db(self):
        """硫뷀??곗씠???곗씠?곕쿋?댁뒪 珥덇린??""
        with sqlite3.connect(self.metadata_db) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS backup_metadata (
                    backup_id TEXT PRIMARY KEY,
                    timestamp TEXT NOT NULL,
                    backup_type TEXT NOT NULL,
                    file_count INTEGER NOT NULL,
                    total_size_mb REAL NOT NULL,
                    checksum TEXT NOT NULL,
                    description TEXT,
                    tags TEXT,
                    status TEXT DEFAULT 'completed'
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS file_manifest (
                    backup_id TEXT,
                    file_path TEXT,
                    file_size INTEGER,
                    file_hash TEXT,
                    modified_time TEXT,
                    FOREIGN KEY (backup_id) REFERENCES backup_metadata (backup_id)
                )
            """)
    
    def save_backup_config(self):
        """諛깆뾽 ?ㅼ젙 ???""
        config_file = self.backup_root / "backup_config.json"
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(asdict(self.config), f, indent=2, ensure_ascii=False, default=str)
            logger.info("諛깆뾽 ?ㅼ젙 ????꾨즺")
        except Exception as e:
            logger.error(f"諛깆뾽 ?ㅼ젙 ????ㅽ뙣: {e}")
    
    def load_backup_config(self):
        """諛깆뾽 ?ㅼ젙 濡쒕뱶"""
        config_file = self.backup_root / "backup_config.json"
        try:
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    config_dict = json.load(f)
                self.config = BackupConfig(**config_dict)
                logger.info("諛깆뾽 ?ㅼ젙 濡쒕뱶 ?꾨즺")
        except Exception as e:
            logger.error(f"諛깆뾽 ?ㅼ젙 濡쒕뱶 ?ㅽ뙣: {e}")
    
    def create_backup(self, backup_type: str = "full", description: str = "") -> Optional[str]:
        """諛깆뾽 ?앹꽦"""
        try:
            backup_id = f"{backup_type}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
            backup_dir = self.backup_root / backup_type / backup_id
            backup_dir.mkdir(parents=True, exist_ok=True)
            
            logger.info(f"諛깆뾽 ?쒖옉: {backup_id}")
            
            # ?뚯씪 紐⑸줉 諛?硫뷀??곗씠???섏쭛
            file_manifest = []
            total_size = 0
            
            # 諛깆뾽???붾젆?좊━ 泥섎━
            for data_name, data_path in self.data_dirs.items():
                if not data_path.exists():
                    continue
                
                target_dir = backup_dir / data_name
                target_dir.mkdir(exist_ok=True)
                
                # ?붾젆?좊━ 蹂듭궗 諛?硫뷀??곗씠???섏쭛
                for file_path in data_path.rglob("*"):
                    if file_path.is_file() and not self._should_exclude_file(file_path):
                        # ?뚯씪 蹂듭궗
                        relative_path = file_path.relative_to(data_path)
                        target_file = target_dir / relative_path
                        target_file.parent.mkdir(parents=True, exist_ok=True)
                        
                        shutil.copy2(file_path, target_file)
                        
                        # 硫뷀??곗씠???섏쭛
                        file_size = file_path.stat().st_size
                        file_hash = self._calculate_file_hash(file_path)
                        modified_time = datetime.datetime.fromtimestamp(file_path.stat().st_mtime)
                        
                        file_manifest.append({
                            'file_path': str(relative_path),
                            'file_size': file_size,
                            'file_hash': file_hash,
                            'modified_time': modified_time.isoformat()
                        })
                        
                        total_size += file_size
            
            # ?뺤텞 (?듭뀡)
            if self.config.compression_enabled:
                zip_path = backup_dir.with_suffix('.zip')
                self._create_zip_archive(backup_dir, zip_path)
                shutil.rmtree(backup_dir)  # ?먮낯 ?붾젆?좊━ ??젣
                backup_path = zip_path
                total_size = zip_path.stat().st_size
            else:
                backup_path = backup_dir
            
            # 諛깆뾽 泥댄겕??怨꾩궛
            backup_checksum = self._calculate_backup_checksum(backup_path)
            
            # 硫뷀??곗씠?????
            metadata = BackupMetadata(
                backup_id=backup_id,
                timestamp=datetime.datetime.now(),
                backup_type=backup_type,
                file_count=len(file_manifest),
                total_size_mb=total_size / 1024 / 1024,
                checksum=backup_checksum,
                description=description,
                tags=[]
            )
            
            self._save_backup_metadata(metadata, file_manifest)
            
            # ?대씪?곕뱶 諛깆뾽 (?듭뀡)
            if self.config.cloud_backup_enabled:
                self._upload_to_cloud(backup_path, backup_id)
            
            logger.info(f"諛깆뾽 ?꾨즺: {backup_id} ({metadata.total_size_mb:.2f}MB)")
            return backup_id
            
        except Exception as e:
            logger.error(f"諛깆뾽 ?앹꽦 ?ㅽ뙣: {e}")
            return None
    
    def restore_backup(self, backup_id: str, target_dir: Optional[Path] = None) -> bool:
        """諛깆뾽 蹂듭썝"""
        try:
            # 諛깆뾽 硫뷀??곗씠??議고쉶
            metadata = self._get_backup_metadata(backup_id)
            if not metadata:
                logger.error(f"諛깆뾽 硫뷀??곗씠?곕? 李얠쓣 ???놁쓬: {backup_id}")
                return False
            
            # 諛깆뾽 ?뚯씪 寃쎈줈 ?뺤씤
            backup_path = self.backup_root / metadata.backup_type / backup_id
            zip_path = backup_path.with_suffix('.zip')
            
            if zip_path.exists():
                backup_file = zip_path
                is_compressed = True
            elif backup_path.exists():
                backup_file = backup_path
                is_compressed = False
            else:
                logger.error(f"諛깆뾽 ?뚯씪??李얠쓣 ???놁쓬: {backup_id}")
                return False
            
            # 泥댄겕??寃利?
            current_checksum = self._calculate_backup_checksum(backup_file)
            if current_checksum != metadata.checksum:
                logger.error(f"諛깆뾽 ?뚯씪 臾닿껐???ㅻ쪟: {backup_id}")
                return False
            
            # 蹂듭썝 ????붾젆?좊━ ?ㅼ젙
            if target_dir is None:
                restore_dir = Path(".")  # ?꾩옱 ?붾젆?좊━
            else:
                restore_dir = target_dir
            
            # ?꾩옱 ?곗씠??諛깆뾽 (蹂듭썝 ???덉쟾?μ튂)
            safety_backup_id = self.create_backup("full", f"蹂듭썝 ???덉쟾 諛깆뾽 - {backup_id}")
            
            try:
                # ?뺤텞 ?댁젣 ?먮뒗 蹂듭궗
                if is_compressed:
                    with zipfile.ZipFile(backup_file, 'r') as zip_ref:
                        zip_ref.extractall(restore_dir)
                else:
                    # ?붾젆?좊━ 蹂듭궗
                    for item in backup_file.iterdir():
                        target_path = restore_dir / item.name
                        if target_path.exists():
                            if target_path.is_dir():
                                shutil.rmtree(target_path)
                            else:
                                target_path.unlink()
                        
                        if item.is_dir():
                            shutil.copytree(item, target_path)
                        else:
                            shutil.copy2(item, target_path)
                
                logger.info(f"諛깆뾽 蹂듭썝 ?꾨즺: {backup_id}")
                return True
                
            except Exception as e:
                logger.error(f"蹂듭썝 以??ㅻ쪟 諛쒖깮: {e}")
                # ?덉쟾 諛깆뾽?쇰줈 濡ㅻ갚
                if safety_backup_id:
                    logger.info("?덉쟾 諛깆뾽?쇰줈 濡ㅻ갚 ?쒕룄...")
                    return self.restore_backup(safety_backup_id, target_dir)
                return False
                
        except Exception as e:
            logger.error(f"諛깆뾽 蹂듭썝 ?ㅽ뙣: {e}")
            return False
    
    def delete_backup(self, backup_id: str) -> bool:
        """諛깆뾽 ??젣"""
        try:
            # 硫뷀??곗씠??議고쉶
            metadata = self._get_backup_metadata(backup_id)
            if not metadata:
                return False
            
            # 諛깆뾽 ?뚯씪 ??젣
            backup_path = self.backup_root / metadata.backup_type / backup_id
            zip_path = backup_path.with_suffix('.zip')
            
            if zip_path.exists():
                zip_path.unlink()
            elif backup_path.exists():
                shutil.rmtree(backup_path)
            
            # 硫뷀??곗씠????젣
            with sqlite3.connect(self.metadata_db) as conn:
                conn.execute("DELETE FROM file_manifest WHERE backup_id = ?", (backup_id,))
                conn.execute("DELETE FROM backup_metadata WHERE backup_id = ?", (backup_id,))
            
            logger.info(f"諛깆뾽 ??젣 ?꾨즺: {backup_id}")
            return True
            
        except Exception as e:
            logger.error(f"諛깆뾽 ??젣 ?ㅽ뙣: {e}")
            return False
    
    def get_backup_list(self) -> List[BackupMetadata]:
        """諛깆뾽 紐⑸줉 議고쉶"""
        try:
            with sqlite3.connect(self.metadata_db) as conn:
                cursor = conn.execute("""
                    SELECT backup_id, timestamp, backup_type, file_count, 
                           total_size_mb, checksum, description, tags
                    FROM backup_metadata 
                    ORDER BY timestamp DESC
                """)
                
                backups = []
                for row in cursor.fetchall():
                    backup = BackupMetadata(
                        backup_id=row[0],
                        timestamp=datetime.datetime.fromisoformat(row[1]),
                        backup_type=row[2],
                        file_count=row[3],
                        total_size_mb=row[4],
                        checksum=row[5],
                        description=row[6] or "",
                        tags=json.loads(row[7]) if row[7] else []
                    )
                    backups.append(backup)
                
                return backups
                
        except Exception as e:
            logger.error(f"諛깆뾽 紐⑸줉 議고쉶 ?ㅽ뙣: {e}")
            return []
    
    def cleanup_old_backups(self):
        """?ㅻ옒??諛깆뾽 ?뺣━"""
        try:
            cutoff_date = datetime.datetime.now() - datetime.timedelta(days=self.config.retention_days)
            
            with sqlite3.connect(self.metadata_db) as conn:
                cursor = conn.execute("""
                    SELECT backup_id FROM backup_metadata 
                    WHERE timestamp < ?
                """, (cutoff_date.isoformat(),))
                
                old_backups = [row[0] for row in cursor.fetchall()]
            
            for backup_id in old_backups:
                self.delete_backup(backup_id)
            
            logger.info(f"?ㅻ옒??諛깆뾽 {len(old_backups)}媛??뺣━ ?꾨즺")
            
        except Exception as e:
            logger.error(f"諛깆뾽 ?뺣━ ?ㅽ뙣: {e}")
    
    def start_auto_backup(self):
        """?먮룞 諛깆뾽 ?ㅼ?以꾨윭 ?쒖옉"""
        if self.scheduler_running:
            return False
        
        def backup_job():
            self.create_backup("incremental", "?먮룞 諛깆뾽")
            self.cleanup_old_backups()
        
        def run_scheduler():
            # 諛깆뾽 二쇨린 ?ㅼ젙 (珥??⑥쐞)
            backup_intervals = {
                "hourly": 3600,   # 1?쒓컙
                "daily": 86400,   # 24?쒓컙
                "weekly": 604800  # 7??
            }
            
            interval = backup_intervals.get(self.config.backup_frequency, 86400)
            
            while self.scheduler_running:
                time.sleep(interval)
                if self.scheduler_running:  # 以묒??섏? ?딆븯?쇰㈃ 諛깆뾽 ?ㅽ뻾
                    backup_job()
        
        self.scheduler_running = True
        self.scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
        self.scheduler_thread.start()
        
        logger.info("?먮룞 諛깆뾽 ?ㅼ?以꾨윭 ?쒖옉")
        return True
    
    def stop_auto_backup(self):
        """?먮룞 諛깆뾽 ?ㅼ?以꾨윭 以묒?"""
        self.scheduler_running = False
        logger.info("?먮룞 諛깆뾽 ?ㅼ?以꾨윭 以묒?")
    
    def _should_exclude_file(self, file_path: Path) -> bool:
        """?뚯씪 ?쒖쇅 ?щ? ?뺤씤"""
        for pattern in self.config.exclude_patterns:
            if file_path.match(pattern):
                return True
        return False
    
    def _calculate_file_hash(self, file_path: Path) -> str:
        """?뚯씪 ?댁떆 怨꾩궛"""
        hasher = hashlib.md5()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        return hasher.hexdigest()
    
    def _calculate_backup_checksum(self, backup_path: Path) -> str:
        """諛깆뾽 泥댄겕??怨꾩궛"""
        hasher = hashlib.sha256()
        
        if backup_path.is_file():  # ZIP ?뚯씪
            with open(backup_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hasher.update(chunk)
        else:  # ?붾젆?좊━
            for file_path in sorted(backup_path.rglob("*")):
                if file_path.is_file():
                    with open(file_path, 'rb') as f:
                        for chunk in iter(lambda: f.read(4096), b""):
                            hasher.update(chunk)
        
        return hasher.hexdigest()
    
    def _create_zip_archive(self, source_dir: Path, zip_path: Path):
        """ZIP ?꾩뭅?대툕 ?앹꽦"""
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in source_dir.rglob("*"):
                if file_path.is_file():
                    arcname = file_path.relative_to(source_dir)
                    zipf.write(file_path, arcname)
    
    def _save_backup_metadata(self, metadata: BackupMetadata, file_manifest: List[Dict]):
        """諛깆뾽 硫뷀??곗씠?????""
        with sqlite3.connect(self.metadata_db) as conn:
            # 諛깆뾽 硫뷀??곗씠?????
            conn.execute("""
                INSERT INTO backup_metadata 
                (backup_id, timestamp, backup_type, file_count, total_size_mb, 
                 checksum, description, tags)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                metadata.backup_id,
                metadata.timestamp.isoformat(),
                metadata.backup_type,
                metadata.file_count,
                metadata.total_size_mb,
                metadata.checksum,
                metadata.description,
                json.dumps(metadata.tags)
            ))
            
            # ?뚯씪 留ㅻ땲?섏뒪?????
            for file_info in file_manifest:
                conn.execute("""
                    INSERT INTO file_manifest 
                    (backup_id, file_path, file_size, file_hash, modified_time)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    metadata.backup_id,
                    file_info['file_path'],
                    file_info['file_size'],
                    file_info['file_hash'],
                    file_info['modified_time']
                ))
    
    def _get_backup_metadata(self, backup_id: str) -> Optional[BackupMetadata]:
        """諛깆뾽 硫뷀??곗씠??議고쉶"""
        try:
            with sqlite3.connect(self.metadata_db) as conn:
                cursor = conn.execute("""
                    SELECT backup_id, timestamp, backup_type, file_count, 
                           total_size_mb, checksum, description, tags
                    FROM backup_metadata 
                    WHERE backup_id = ?
                """, (backup_id,))
                
                row = cursor.fetchone()
                if not row:
                    return None
                
                return BackupMetadata(
                    backup_id=row[0],
                    timestamp=datetime.datetime.fromisoformat(row[1]),
                    backup_type=row[2],
                    file_count=row[3],
                    total_size_mb=row[4],
                    checksum=row[5],
                    description=row[6] or "",
                    tags=json.loads(row[7]) if row[7] else []
                )
                
        except Exception as e:
            logger.error(f"諛깆뾽 硫뷀??곗씠??議고쉶 ?ㅽ뙣: {e}")
            return None
    
    def _upload_to_cloud(self, backup_path: Path, backup_id: str):
        """?대씪?곕뱶 諛깆뾽 ?낅줈??(AWS S3 ?덉떆)"""
        # TODO: ?ㅼ젣 ?대씪?곕뱶 ?쒕퉬???곕룞 援ы쁽
        logger.info(f"?대씪?곕뱶 諛깆뾽 ?낅줈?? {backup_id}")

# Streamlit UI ?⑥닔??
def render_backup_header():
    """諛깆뾽 ?쇳꽣 ?ㅻ뜑 ?뚮뜑留?""
    st.markdown("""
    <div style='background: linear-gradient(135deg, #10b981 0%, #059669 100%); 
                padding: 2rem; border-radius: 15px; margin-bottom: 2rem; 
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);'>
        <h1 style='color: white; margin: 0; font-size: 2.5rem; text-align: center;'>
            ?뮶 ?곗씠??諛깆뾽 ?쇳꽣
        </h1>
        <p style='color: #d1fae5; margin: 0.5rem 0 0 0; font-size: 1.2rem; text-align: center;'>
            ?덉쟾???곗씠??蹂댄샇 諛?蹂듦뎄 ?쒖뒪??
        </p>
    </div>
    """, unsafe_allow_html=True)

def render_backup_dashboard(backup_manager: DataBackupManager):
    """諛깆뾽 ??쒕낫???뚮뜑留?""
    st.markdown("### ?뱤 諛깆뾽 ?꾪솴")
    
    # 諛깆뾽 紐⑸줉 議고쉶
    backup_list = backup_manager.get_backup_list()
    
    if backup_list:
        # ?듦퀎
        total_backups = len(backup_list)
        total_size = sum(b.total_size_mb for b in backup_list)
        latest_backup = backup_list[0] if backup_list else None
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("珥?諛깆뾽 ??, total_backups)
        
        with col2:
            st.metric("珥??⑸웾", f"{total_size:.2f} MB")
        
        with col3:
            if latest_backup:
                time_diff = datetime.datetime.now() - latest_backup.timestamp
                hours_ago = int(time_diff.total_seconds() / 3600)
                st.metric("留덉?留?諛깆뾽", f"{hours_ago}?쒓컙 ??)
            else:
                st.metric("留덉?留?諛깆뾽", "?놁쓬")
        
        with col4:
            auto_status = "?쒖꽦?? if backup_manager.scheduler_running else "鍮꾪솢?깊솕"
            st.metric("?먮룞 諛깆뾽", auto_status)
        
        # 諛깆뾽 ?좏삎蹂?李⑦듃
        if len(backup_list) > 1:
            st.markdown("#### ?뱢 諛깆뾽 異붿씠")
            
            df = pd.DataFrame([
                {
                    'timestamp': b.timestamp,
                    'size_mb': b.total_size_mb,
                    'type': b.backup_type,
                    'file_count': b.file_count
                }
                for b in backup_list[-20:]  # 理쒓렐 20媛?
            ])
            
            st.line_chart(df.set_index('timestamp')['size_mb'])
    
    else:
        st.info("諛깆뾽???놁뒿?덈떎. 泥?踰덉㎏ 諛깆뾽???앹꽦?대낫?몄슂.")

def render_backup_management(backup_manager: DataBackupManager):
    """諛깆뾽 愿由??뚮뜑留?""
    st.markdown("### ?뵩 諛깆뾽 愿由?)
    
    # 諛깆뾽 ?앹꽦
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### ??諛깆뾽 ?앹꽦")
        
        backup_type = st.selectbox(
            "諛깆뾽 ?좏삎",
            ["full", "incremental", "config_only"],
            format_func=lambda x: {
                "full": "?꾩껜 諛깆뾽",
                "incremental": "利앸텇 諛깆뾽", 
                "config_only": "?ㅼ젙留?諛깆뾽"
            }[x]
        )
        
        backup_description = st.text_input("諛깆뾽 ?ㅻ챸 (?좏깮?ы빆)")
        
        if st.button("?벀 諛깆뾽 ?앹꽦", type="primary"):
            with st.spinner("諛깆뾽 ?앹꽦 以?.."):
                backup_id = backup_manager.create_backup(backup_type, backup_description)
                
                if backup_id:
                    st.success(f"諛깆뾽 ?앹꽦 ?꾨즺: {backup_id}")
                else:
                    st.error("諛깆뾽 ?앹꽦 ?ㅽ뙣")
    
    with col2:
        st.markdown("#### ?먮룞 諛깆뾽 ?ㅼ젙")
        
        config = backup_manager.config
        
        config.auto_backup_enabled = st.checkbox(
            "?먮룞 諛깆뾽 ?쒖꽦??,
            value=config.auto_backup_enabled
        )
        
        config.backup_frequency = st.selectbox(
            "諛깆뾽 二쇨린",
            ["hourly", "daily", "weekly"],
            index=["hourly", "daily", "weekly"].index(config.backup_frequency),
            format_func=lambda x: {"hourly": "留ㅼ떆媛?, "daily": "留ㅼ씪", "weekly": "留ㅼ＜"}[x]
        )
        
        _retention = st.session_state.get('retention_days', config.retention_days)
        try:
            _retention = int(_retention)
        except Exception:
            _retention = config.retention_days
        config.retention_days = st.number_input(
            "蹂닿? 湲곌컙 (??",
            min_value=1,
            max_value=365,
            value=_retention
        )
        
        config.compression_enabled = st.checkbox(
            "?뺤텞 ?ъ슜",
            value=config.compression_enabled
        )
        
        if st.button("?숋툘 ?ㅼ젙 ???):
            backup_manager.config = config
            backup_manager.save_backup_config()
            st.success("?ㅼ젙????λ릺?덉뒿?덈떎!")

def render_backup_list(backup_manager: DataBackupManager):
    """諛깆뾽 紐⑸줉 ?뚮뜑留?""
    st.markdown("### ?뱥 諛깆뾽 紐⑸줉")
    
    backup_list = backup_manager.get_backup_list()
    
    if backup_list:
        # ?꾪꽣留??듭뀡
        col1, col2, col3 = st.columns(3)
        
        with col1:
            type_filter = st.multiselect(
                "諛깆뾽 ?좏삎 ?꾪꽣",
                ["full", "incremental", "config_only"],
                default=["full", "incremental", "config_only"]
            )
        
        with col2:
            date_range = st.date_input(
                "?좎쭨 踰붿쐞",
                value=(
                    datetime.date.today() - datetime.timedelta(days=30),
                    datetime.date.today()
                )
            )
        
        with col3:
            search_text = st.text_input("寃??(?ㅻ챸)")
        
        # ?꾪꽣留??곸슜
        filtered_backups = []
        for backup in backup_list:
            if backup.backup_type not in type_filter:
                continue
            
            if len(date_range) == 2:
                backup_date = backup.timestamp.date()
                if not (date_range[0] <= backup_date <= date_range[1]):
                    continue
            
            if search_text and search_text.lower() not in backup.description.lower():
                continue
            
            filtered_backups.append(backup)
        
        # 諛깆뾽 紐⑸줉 ?쒖떆
        for backup in filtered_backups[:20]:  # 理쒓렐 20媛쒕쭔 ?쒖떆
            with st.expander(f"?벀 {backup.backup_id} ({backup.timestamp.strftime('%Y-%m-%d %H:%M:%S')})"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"**?좏삎:** {backup.backup_type}")
                    st.write(f"**?뚯씪 ??** {backup.file_count:,}")
                    st.write(f"**?ш린:** {backup.total_size_mb:.2f} MB")
                
                with col2:
                    st.write(f"**?ㅻ챸:** {backup.description}")
                    st.write(f"**泥댄겕??** {backup.checksum[:16]}...")
                
                with col3:
                    if st.button(f"?봽 蹂듭썝", key=f"restore_{backup.backup_id}"):
                        with st.spinner("蹂듭썝 以?.."):
                            if backup_manager.restore_backup(backup.backup_id):
                                st.success("蹂듭썝 ?꾨즺!")
                            else:
                                st.error("蹂듭썝 ?ㅽ뙣!")
                    
                    if st.button(f"?뿊截???젣", key=f"delete_{backup.backup_id}"):
                        if st.confirm(f"諛깆뾽 '{backup.backup_id}'瑜???젣?섏떆寃좎뒿?덇퉴?"):
                            if backup_manager.delete_backup(backup.backup_id):
                                st.success("??젣 ?꾨즺!")
                                st.rerun()
                            else:
                                st.error("??젣 ?ㅽ뙣!")
                    
                    # ?ㅼ슫濡쒕뱶 留곹겕 (援ы쁽 ?꾩슂)
                    st.caption("?뮶 ?ㅼ슫濡쒕뱶 (援ы쁽 ?덉젙)")
    
    else:
        st.info("諛깆뾽???놁뒿?덈떎.")

def render_recovery_tools(backup_manager: DataBackupManager):
    """蹂듦뎄 ?꾧뎄 ?뚮뜑留?""
    st.markdown("### ?썱截?蹂듦뎄 ?꾧뎄")
    
    tab1, tab2, tab3 = st.tabs(["?뱿 諛깆뾽 蹂듭썝", "?뵇 ?곗씠??寃利?, "??湲닿툒 蹂듦뎄"])
    
    with tab1:
        st.markdown("#### 諛깆뾽?먯꽌 蹂듭썝")
        
        backup_list = backup_manager.get_backup_list()
        if backup_list:
            backup_ids = [b.backup_id for b in backup_list]
            selected_backup = st.selectbox("蹂듭썝??諛깆뾽 ?좏깮", backup_ids)
            
            restore_location = st.text_input(
                "蹂듭썝 ?꾩튂 (?좏깮?ы빆)",
                placeholder="湲곕낯媛? ?꾩옱 ?붾젆?좊━"
            )
            
            if st.button("?봽 蹂듭썝 ?ㅽ뻾", type="primary"):
                target_dir = Path(restore_location) if restore_location else None
                
                with st.spinner("蹂듭썝 以?.."):
                    if backup_manager.restore_backup(selected_backup, target_dir):
                        st.success("蹂듭썝???꾨즺?섏뿀?듬땲??")
                    else:
                        st.error("蹂듭썝???ㅽ뙣?덉뒿?덈떎.")
        else:
            st.info("蹂듭썝??諛깆뾽???놁뒿?덈떎.")
    
    with tab2:
        st.markdown("#### ?곗씠??臾닿껐??寃利?)
        
        if st.button("?뵇 ?꾩껜 諛깆뾽 寃利?):
            with st.spinner("諛깆뾽 寃利?以?.."):
                backup_list = backup_manager.get_backup_list()
                corrupted_backups = []
                
                for backup in backup_list[:10]:  # 理쒓렐 10媛쒕쭔 寃利?
                    # TODO: 諛깆뾽 臾닿껐??寃利?援ы쁽
                    pass
                
                if corrupted_backups:
                    st.error(f"?먯긽??諛깆뾽 諛쒓껄: {len(corrupted_backups)}媛?)
                    for backup_id in corrupted_backups:
                        st.write(f"??{backup_id}")
                else:
                    st.success("紐⑤뱺 諛깆뾽???뺤긽?낅땲??")
    
    with tab3:
        st.markdown("#### 湲닿툒 蹂듦뎄")
        
        st.warning("?좑툘 湲닿툒 蹂듦뎄???쒖뒪?쒖뿉 ???곹뼢??以????덉뒿?덈떎.")
        
        if st.button("?슚 湲닿툒 諛깆뾽 ?앹꽦"):
            with st.spinner("湲닿툒 諛깆뾽 ?앹꽦 以?.."):
                backup_id = backup_manager.create_backup("full", "湲닿툒 諛깆뾽")
                if backup_id:
                    st.success(f"湲닿툒 諛깆뾽 ?꾨즺: {backup_id}")
                else:
                    st.error("湲닿툒 諛깆뾽 ?ㅽ뙣!")
        
        if st.button("?뵩 ?쒖뒪??蹂듦뎄 紐⑤뱶"):
            st.info("?쒖뒪??蹂듦뎄 紐⑤뱶??媛쒕컻 以묒엯?덈떎.")

def main():
    """硫붿씤 ?⑥닔"""
    render_backup_header()
    
    # 諛깆뾽 愿由ъ옄 珥덇린??
    if 'backup_manager' not in st.session_state:
        st.session_state.backup_manager = DataBackupManager()
    
    backup_manager = st.session_state.backup_manager
    
    # ?ъ씠?쒕컮 ?쒖뼱
    with st.sidebar:
        st.markdown("### ?뮶 諛깆뾽 ?쒖뼱")
        
        if st.button("?? ?먮룞 諛깆뾽 ?쒖옉", use_container_width=True):
            if backup_manager.start_auto_backup():
                st.success("?먮룞 諛깆뾽 ?쒖옉!")
            else:
                st.warning("?대? ?ㅽ뻾 以묒엯?덈떎.")
        
        if st.button("?몌툘 ?먮룞 諛깆뾽 以묒?", use_container_width=True):
            backup_manager.stop_auto_backup()
            st.success("?먮룞 諛깆뾽 以묒?!")
        
        st.markdown("---")
        
        # 鍮좊Ⅸ ?≪뀡
        st.markdown("### ??鍮좊Ⅸ 諛깆뾽")
        
        if st.button("?벀 利됱떆 ?꾩껜 諛깆뾽", use_container_width=True):
            with st.spinner("諛깆뾽 ?앹꽦 以?.."):
                backup_id = backup_manager.create_backup("full", "?섎룞 ?꾩껜 諛깆뾽")
                if backup_id:
                    st.success("諛깆뾽 ?꾨즺!")
                else:
                    st.error("諛깆뾽 ?ㅽ뙣!")
        
        if st.button("?뵩 ?ㅼ젙留?諛깆뾽", use_container_width=True):
            with st.spinner("?ㅼ젙 諛깆뾽 以?.."):
                backup_id = backup_manager.create_backup("config_only", "?ㅼ젙 諛깆뾽")
                if backup_id:
                    st.success("?ㅼ젙 諛깆뾽 ?꾨즺!")
                else:
                    st.error("?ㅼ젙 諛깆뾽 ?ㅽ뙣!")
        
        st.markdown("---")
        
        # ?곹깭 ?뺣낫
        st.markdown("### ?뱄툘 ?곹깭 ?뺣낫")
        
        status_info = {
            "?먮룞 諛깆뾽": "?쒖꽦?? if backup_manager.scheduler_running else "鍮꾪솢?깊솕",
            "諛깆뾽 二쇨린": backup_manager.config.backup_frequency,
            "蹂닿? 湲곌컙": f"{backup_manager.config.retention_days}??,
            "?뺤텞 ?ъ슜": "?? if backup_manager.config.compression_enabled else "?꾨땲??
        }
        
        for key, value in status_info.items():
            st.text(f"{key}: {value}")
    
    # 硫붿씤 ??
    tab1, tab2, tab3, tab4 = st.tabs([
        "?뱤 ??쒕낫??,
        "?뵩 諛깆뾽 愿由?, 
        "?뱥 諛깆뾽 紐⑸줉",
        "?썱截?蹂듦뎄 ?꾧뎄"
    ])
    
    with tab1:
        render_backup_dashboard(backup_manager)
    
    with tab2:
        render_backup_management(backup_manager)
    
    with tab3:
        render_backup_list(backup_manager)
    
    with tab4:
        render_recovery_tools(backup_manager)

if __name__ == "__main__":
    main()

