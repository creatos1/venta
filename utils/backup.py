"""
Backup and restore utilities for the Sales Automation Platform
Handles database backup, restore, and data management operations
"""

import os
import shutil
import sqlite3
import json
import zipfile
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import hashlib

class BackupManager:
    """Comprehensive backup and restore manager"""
    
    def __init__(self, db_path: str = "sales_automation.db", backup_dir: str = "backups"):
        self.db_path = db_path
        self.backup_dir = backup_dir
        self.logger = logging.getLogger(__name__)
        
        # Ensure backup directory exists
        os.makedirs(backup_dir, exist_ok=True)
        
        # Configuration for backup retention
        self.retention_config = {
            'daily_backups_to_keep': 7,
            'weekly_backups_to_keep': 4,
            'monthly_backups_to_keep': 12
        }
    
    def create_full_backup(self, backup_name: Optional[str] = None) -> Tuple[bool, str]:
        """
        Create a comprehensive backup including database, config, and logs
        
        Args:
            backup_name: Custom name for backup (optional)
            
        Returns:
            Tuple of (success, backup_path)
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = backup_name or f"full_backup_{timestamp}"
            
            # Create backup directory
            backup_path = os.path.join(self.backup_dir, backup_name)
            os.makedirs(backup_path, exist_ok=True)
            
            # Backup database
            db_backup_path = os.path.join(backup_path, "database.db")
            db_success = self._backup_database(db_backup_path)
            
            # Backup configuration files
            config_success = self._backup_config_files(backup_path)
            
            # Backup logs (recent logs only)
            logs_success = self._backup_recent_logs(backup_path)
            
            # Create backup metadata
            metadata = self._create_backup_metadata(backup_name, backup_path)
            metadata_path = os.path.join(backup_path, "backup_metadata.json")
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, default=str)
            
            # Create compressed archive
            zip_path = f"{backup_path}.zip"
            self._create_zip_archive(backup_path, zip_path)
            
            # Remove uncompressed backup folder
            shutil.rmtree(backup_path)
            
            success = db_success and config_success
            if success:
                self.logger.info(f"Full backup created successfully: {zip_path}")
            else:
                self.logger.warning(f"Backup created with some issues: {zip_path}")
            
            return success, zip_path
            
        except Exception as e:
            self.logger.error(f"Error creating full backup: {e}")
            return False, ""
    
    def create_database_backup(self, backup_name: Optional[str] = None) -> Tuple[bool, str]:
        """
        Create database-only backup
        
        Args:
            backup_name: Custom name for backup (optional)
            
        Returns:
            Tuple of (success, backup_path)
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = backup_name or f"db_backup_{timestamp}.db"
            
            if not backup_name.endswith('.db'):
                backup_name += '.db'
            
            backup_path = os.path.join(self.backup_dir, backup_name)
            
            success = self._backup_database(backup_path)
            
            if success:
                self.logger.info(f"Database backup created: {backup_path}")
            
            return success, backup_path
            
        except Exception as e:
            self.logger.error(f"Error creating database backup: {e}")
            return False, ""
    
    def restore_full_backup(self, backup_path: str) -> Tuple[bool, str]:
        """
        Restore from a full backup archive
        
        Args:
            backup_path: Path to the backup zip file
            
        Returns:
            Tuple of (success, message)
        """
        try:
            if not os.path.exists(backup_path):
                return False, "Backup file not found"
            
            # Create temporary extraction directory
            extract_dir = os.path.join(self.backup_dir, "temp_restore")
            os.makedirs(extract_dir, exist_ok=True)
            
            # Extract backup archive
            with zipfile.ZipFile(backup_path, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)
            
            # Verify backup integrity
            metadata_path = os.path.join(extract_dir, "backup_metadata.json")
            if not os.path.exists(metadata_path):
                shutil.rmtree(extract_dir)
                return False, "Invalid backup file - metadata missing"
            
            # Load and verify metadata
            with open(metadata_path, 'r', encoding='utf-8') as f:
                metadata = json.load(f)
            
            if not self._verify_backup_integrity(extract_dir, metadata):
                shutil.rmtree(extract_dir)
                return False, "Backup integrity check failed"
            
            # Create backup of current state before restore
            current_backup_success, current_backup_path = self.create_full_backup("pre_restore_backup")
            if current_backup_success:
                self.logger.info(f"Current state backed up to: {current_backup_path}")
            
            # Restore database
            db_path = os.path.join(extract_dir, "database.db")
            if os.path.exists(db_path):
                db_success = self._restore_database(db_path)
            else:
                db_success = False
            
            # Restore configuration files
            config_success = self._restore_config_files(extract_dir)
            
            # Cleanup
            shutil.rmtree(extract_dir)
            
            if db_success and config_success:
                message = "Full restore completed successfully"
                self.logger.info(message)
                return True, message
            else:
                message = "Restore completed with some issues"
                self.logger.warning(message)
                return False, message
            
        except Exception as e:
            error_msg = f"Error during restore: {e}"
            self.logger.error(error_msg)
            return False, error_msg
    
    def restore_database_backup(self, backup_path: str) -> Tuple[bool, str]:
        """
        Restore database from backup file
        
        Args:
            backup_path: Path to the database backup file
            
        Returns:
            Tuple of (success, message)
        """
        try:
            if not os.path.exists(backup_path):
                return False, "Backup file not found"
            
            # Verify it's a valid SQLite database
            if not self._verify_database_file(backup_path):
                return False, "Invalid database backup file"
            
            # Create backup of current database
            current_backup_path = f"{self.db_path}.pre_restore_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            if os.path.exists(self.db_path):
                shutil.copy2(self.db_path, current_backup_path)
                self.logger.info(f"Current database backed up to: {current_backup_path}")
            
            # Restore database
            success = self._restore_database(backup_path)
            
            if success:
                message = "Database restored successfully"
                self.logger.info(message)
                return True, message
            else:
                message = "Database restore failed"
                self.logger.error(message)
                return False, message
                
        except Exception as e:
            error_msg = f"Error restoring database: {e}"
            self.logger.error(error_msg)
            return False, error_msg
    
    def get_backup_list(self) -> List[Dict[str, Any]]:
        """Get list of available backups with metadata"""
        try:
            backups = []
            
            for item in os.listdir(self.backup_dir):
                item_path = os.path.join(self.backup_dir, item)
                
                if item.endswith('.zip'):
                    # Full backup archive
                    backup_info = self._get_archive_info(item_path)
                    backup_info['type'] = 'full'
                    backup_info['name'] = item
                    backups.append(backup_info)
                
                elif item.endswith('.db'):
                    # Database backup
                    backup_info = self._get_file_info(item_path)
                    backup_info['type'] = 'database'
                    backup_info['name'] = item
                    backups.append(backup_info)
            
            # Sort by creation time (newest first)
            backups.sort(key=lambda x: x['created_at'], reverse=True)
            
            return backups
            
        except Exception as e:
            self.logger.error(f"Error getting backup list: {e}")
            return []
    
    def cleanup_old_backups(self) -> Dict[str, int]:
        """Clean up old backups based on retention policy"""
        try:
            cleanup_stats = {
                'deleted_files': 0,
                'freed_space_mb': 0,
                'kept_files': 0
            }
            
            backups = self.get_backup_list()
            now = datetime.now()
            
            # Categorize backups by age
            daily_backups = []
            weekly_backups = []
            monthly_backups = []
            old_backups = []
            
            for backup in backups:
                created_at = datetime.fromisoformat(backup['created_at'].replace('Z', '+00:00')).replace(tzinfo=None)
                age_days = (now - created_at).days
                
                if age_days <= 7:
                    daily_backups.append(backup)
                elif age_days <= 30:
                    weekly_backups.append(backup)
                elif age_days <= 365:
                    monthly_backups.append(backup)
                else:
                    old_backups.append(backup)
            
            # Apply retention policy
            to_delete = []
            
            # Keep only recent daily backups
            if len(daily_backups) > self.retention_config['daily_backups_to_keep']:
                to_delete.extend(daily_backups[self.retention_config['daily_backups_to_keep']:])
            
            # Keep only recent weekly backups
            if len(weekly_backups) > self.retention_config['weekly_backups_to_keep']:
                to_delete.extend(weekly_backups[self.retention_config['weekly_backups_to_keep']:])
            
            # Keep only recent monthly backups
            if len(monthly_backups) > self.retention_config['monthly_backups_to_keep']:
                to_delete.extend(monthly_backups[self.retention_config['monthly_backups_to_keep']:])
            
            # Delete all very old backups
            to_delete.extend(old_backups)
            
            # Perform deletion
            for backup in to_delete:
                backup_path = os.path.join(self.backup_dir, backup['name'])
                try:
                    file_size_mb = backup['size_mb']
                    os.remove(backup_path)
                    cleanup_stats['deleted_files'] += 1
                    cleanup_stats['freed_space_mb'] += file_size_mb
                    self.logger.info(f"Deleted old backup: {backup['name']}")
                except Exception as e:
                    self.logger.error(f"Error deleting backup {backup['name']}: {e}")
            
            cleanup_stats['kept_files'] = len(backups) - cleanup_stats['deleted_files']
            
            self.logger.info(f"Backup cleanup completed: deleted {cleanup_stats['deleted_files']} files, "
                           f"freed {cleanup_stats['freed_space_mb']:.2f} MB")
            
            return cleanup_stats
            
        except Exception as e:
            self.logger.error(f"Error during backup cleanup: {e}")
            return {'error': str(e)}
    
    def verify_backup_integrity(self, backup_path: str) -> Tuple[bool, str]:
        """Verify the integrity of a backup file"""
        try:
            if not os.path.exists(backup_path):
                return False, "Backup file not found"
            
            if backup_path.endswith('.zip'):
                # Verify full backup archive
                try:
                    with zipfile.ZipFile(backup_path, 'r') as zip_ref:
                        # Test the archive
                        test_result = zip_ref.testzip()
                        if test_result:
                            return False, f"Archive corruption detected in: {test_result}"
                        
                        # Check for required files
                        file_list = zip_ref.namelist()
                        if 'backup_metadata.json' not in file_list:
                            return False, "Metadata file missing from backup"
                        
                        if 'database.db' not in file_list:
                            return False, "Database file missing from backup"
                    
                    return True, "Full backup integrity verified"
                    
                except zipfile.BadZipFile:
                    return False, "Invalid or corrupted zip file"
            
            elif backup_path.endswith('.db'):
                # Verify database backup
                if self._verify_database_file(backup_path):
                    return True, "Database backup integrity verified"
                else:
                    return False, "Database backup is corrupted or invalid"
            
            else:
                return False, "Unknown backup file type"
                
        except Exception as e:
            error_msg = f"Error verifying backup integrity: {e}"
            self.logger.error(error_msg)
            return False, error_msg
    
    def export_data_to_csv(self, export_dir: str = "exports") -> Dict[str, str]:
        """Export database data to CSV files"""
        try:
            os.makedirs(export_dir, exist_ok=True)
            
            exported_files = {}
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get all tables
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = [row[0] for row in cursor.fetchall()]
                
                for table in tables:
                    if table.startswith('sqlite_'):
                        continue  # Skip system tables
                    
                    try:
                        # Get table data
                        cursor.execute(f"SELECT * FROM {table}")
                        rows = cursor.fetchall()
                        
                        if not rows:
                            continue
                        
                        # Get column names
                        cursor.execute(f"PRAGMA table_info({table})")
                        columns = [row[1] for row in cursor.fetchall()]
                        
                        # Export to CSV
                        csv_file = os.path.join(export_dir, f"{table}.csv")
                        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                            import csv
                            writer = csv.writer(f)
                            writer.writerow(columns)  # Header
                            writer.writerows(rows)
                        
                        exported_files[table] = csv_file
                        self.logger.info(f"Exported {len(rows)} rows from {table} to CSV")
                        
                    except Exception as e:
                        self.logger.error(f"Error exporting table {table}: {e}")
            
            return exported_files
            
        except Exception as e:
            self.logger.error(f"Error exporting data to CSV: {e}")
            return {}
    
    def get_database_statistics(self) -> Dict[str, Any]:
        """Get comprehensive database statistics"""
        try:
            stats = {}
            
            if not os.path.exists(self.db_path):
                return {'error': 'Database file not found'}
            
            # File statistics
            file_stats = os.stat(self.db_path)
            stats['file_size_mb'] = round(file_stats.st_size / (1024 * 1024), 2)
            stats['last_modified'] = datetime.fromtimestamp(file_stats.st_mtime).isoformat()
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Table statistics
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = [row[0] for row in cursor.fetchall() if not row[0].startswith('sqlite_')]
                
                stats['tables'] = {}
                total_records = 0
                
                for table in tables:
                    try:
                        cursor.execute(f"SELECT COUNT(*) FROM {table}")
                        count = cursor.fetchone()[0]
                        stats['tables'][table] = count
                        total_records += count
                    except Exception as e:
                        stats['tables'][table] = f"Error: {e}"
                
                stats['total_records'] = total_records
                
                # Database integrity check
                cursor.execute("PRAGMA integrity_check;")
                integrity_result = cursor.fetchone()[0]
                stats['integrity'] = integrity_result == 'ok'
                
                # Page statistics
                cursor.execute("PRAGMA page_count;")
                page_count = cursor.fetchone()[0]
                cursor.execute("PRAGMA page_size;")
                page_size = cursor.fetchone()[0]
                stats['pages'] = {
                    'count': page_count,
                    'size': page_size,
                    'total_size_mb': round((page_count * page_size) / (1024 * 1024), 2)
                }
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Error getting database statistics: {e}")
            return {'error': str(e)}
    
    def schedule_automatic_backup(self, interval_hours: int = 24) -> bool:
        """Schedule automatic backups (would integrate with the scheduler)"""
        try:
            # This would be called by the automation scheduler
            # For now, we'll just log the intention
            self.logger.info(f"Automatic backup scheduled every {interval_hours} hours")
            return True
        except Exception as e:
            self.logger.error(f"Error scheduling automatic backup: {e}")
            return False
    
    # Private helper methods
    
    def _backup_database(self, backup_path: str) -> bool:
        """Create database backup using SQLite backup API"""
        try:
            if not os.path.exists(self.db_path):
                self.logger.error("Source database file not found")
                return False
            
            # Use SQLite's backup API for consistent backup
            source_conn = sqlite3.connect(self.db_path)
            backup_conn = sqlite3.connect(backup_path)
            
            source_conn.backup(backup_conn)
            
            source_conn.close()
            backup_conn.close()
            
            # Verify backup
            if self._verify_database_file(backup_path):
                self.logger.debug(f"Database backed up to: {backup_path}")
                return True
            else:
                self.logger.error("Backup verification failed")
                return False
                
        except Exception as e:
            self.logger.error(f"Error backing up database: {e}")
            return False
    
    def _restore_database(self, backup_path: str) -> bool:
        """Restore database from backup"""
        try:
            if not self._verify_database_file(backup_path):
                return False
            
            # Close any existing connections (in a real app, you'd handle this differently)
            # For now, we'll just copy the file
            shutil.copy2(backup_path, self.db_path)
            
            # Verify restored database
            if self._verify_database_file(self.db_path):
                self.logger.info("Database restored successfully")
                return True
            else:
                self.logger.error("Restored database verification failed")
                return False
                
        except Exception as e:
            self.logger.error(f"Error restoring database: {e}")
            return False
    
    def _backup_config_files(self, backup_path: str) -> bool:
        """Backup configuration files"""
        try:
            config_dir = os.path.join(backup_path, "config")
            os.makedirs(config_dir, exist_ok=True)
            
            # Backup config files
            config_files = ["config/api_credentials.json", "config/encryption.key"]
            
            for config_file in config_files:
                if os.path.exists(config_file):
                    dest_path = os.path.join(config_dir, os.path.basename(config_file))
                    shutil.copy2(config_file, dest_path)
            
            return True
        except Exception as e:
            self.logger.error(f"Error backing up config files: {e}")
            return False
    
    def _restore_config_files(self, extract_dir: str) -> bool:
        """Restore configuration files"""
        try:
            config_source = os.path.join(extract_dir, "config")
            if not os.path.exists(config_source):
                return True  # No config to restore
            
            os.makedirs("config", exist_ok=True)
            
            for config_file in os.listdir(config_source):
                source_path = os.path.join(config_source, config_file)
                dest_path = os.path.join("config", config_file)
                shutil.copy2(source_path, dest_path)
            
            return True
        except Exception as e:
            self.logger.error(f"Error restoring config files: {e}")
            return False
    
    def _backup_recent_logs(self, backup_path: str, days: int = 7) -> bool:
        """Backup recent log files"""
        try:
            if not os.path.exists("logs"):
                return True  # No logs to backup
            
            logs_dir = os.path.join(backup_path, "logs")
            os.makedirs(logs_dir, exist_ok=True)
            
            cutoff_time = datetime.now() - timedelta(days=days)
            
            for log_file in os.listdir("logs"):
                if log_file.endswith('.log'):
                    log_path = os.path.join("logs", log_file)
                    
                    # Check if file is recent
                    if os.path.getmtime(log_path) >= cutoff_time.timestamp():
                        dest_path = os.path.join(logs_dir, log_file)
                        shutil.copy2(log_path, dest_path)
            
            return True
        except Exception as e:
            self.logger.error(f"Error backing up logs: {e}")
            return False
    
    def _create_backup_metadata(self, backup_name: str, backup_path: str) -> Dict[str, Any]:
        """Create backup metadata"""
        return {
            'backup_name': backup_name,
            'created_at': datetime.now().isoformat(),
            'version': '1.0',
            'database_size': os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0,
            'files_included': os.listdir(backup_path),
            'checksum': self._calculate_directory_checksum(backup_path)
        }
    
    def _create_zip_archive(self, source_dir: str, zip_path: str) -> bool:
        """Create compressed zip archive"""
        try:
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(source_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, source_dir)
                        zipf.write(file_path, arcname)
            return True
        except Exception as e:
            self.logger.error(f"Error creating zip archive: {e}")
            return False
    
    def _verify_database_file(self, db_path: str) -> bool:
        """Verify that a file is a valid SQLite database"""
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()
            conn.close()
            return len(tables) > 0
        except Exception:
            return False
    
    def _verify_backup_integrity(self, extract_dir: str, metadata: Dict[str, Any]) -> bool:
        """Verify backup integrity using metadata"""
        try:
            # Check if all files are present
            actual_files = set()
            for root, dirs, files in os.walk(extract_dir):
                for file in files:
                    rel_path = os.path.relpath(os.path.join(root, file), extract_dir)
                    actual_files.add(rel_path)
            
            expected_files = set(metadata.get('files_included', []))
            
            return actual_files == expected_files
        except Exception as e:
            self.logger.error(f"Error verifying backup integrity: {e}")
            return False
    
    def _get_archive_info(self, archive_path: str) -> Dict[str, Any]:
        """Get information about a backup archive"""
        try:
            stat_info = os.stat(archive_path)
            
            info = {
                'size_mb': round(stat_info.st_size / (1024 * 1024), 2),
                'created_at': datetime.fromtimestamp(stat_info.st_ctime).isoformat(),
                'modified_at': datetime.fromtimestamp(stat_info.st_mtime).isoformat()
            }
            
            # Try to read metadata from archive
            try:
                with zipfile.ZipFile(archive_path, 'r') as zipf:
                    if 'backup_metadata.json' in zipf.namelist():
                        with zipf.open('backup_metadata.json') as f:
                            metadata = json.load(f)
                            info.update(metadata)
            except Exception:
                pass  # Ignore metadata reading errors
            
            return info
        except Exception as e:
            return {'error': str(e)}
    
    def _get_file_info(self, file_path: str) -> Dict[str, Any]:
        """Get information about a backup file"""
        try:
            stat_info = os.stat(file_path)
            
            return {
                'size_mb': round(stat_info.st_size / (1024 * 1024), 2),
                'created_at': datetime.fromtimestamp(stat_info.st_ctime).isoformat(),
                'modified_at': datetime.fromtimestamp(stat_info.st_mtime).isoformat()
            }
        except Exception as e:
            return {'error': str(e)}
    
    def _calculate_directory_checksum(self, directory: str) -> str:
        """Calculate checksum for directory contents"""
        try:
            hash_md5 = hashlib.md5()
            for root, dirs, files in os.walk(directory):
                for file in sorted(files):  # Sort for consistent results
                    file_path = os.path.join(root, file)
                    with open(file_path, 'rb') as f:
                        for chunk in iter(lambda: f.read(4096), b""):
                            hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            self.logger.error(f"Error calculating directory checksum: {e}")
            return ""
