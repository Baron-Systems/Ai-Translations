#!/usr/bin/env python3
"""
AI Translation Script for Frappe Apps using Groq API

This script automatically translates Frappe app translation files following
Frappe's official translation standards.

Usage:
    python ai_translate.py --apps app1 app2 --lang ar
    python ai_translate.py --all-apps --lang ar --source-lang en
"""

import os
import sys
import json
import csv
import re
import argparse
import logging
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Set
from collections import defaultdict
import time

try:
    from groq import Groq
except ImportError:
    print("ERROR: groq package not installed. Run: pip install groq")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FrappeTranslationTranslator:
    """Handles AI translation of Frappe translation files using Groq API."""
    
    def __init__(self, api_key: str, source_lang: str = "en", target_lang: str = "ar"):
        """
        Initialize the translator.
        
        Args:
            api_key: Groq API key
            source_lang: Source language code (default: en)
            target_lang: Target language code (default: ar)
        """
        self.client = Groq(api_key=api_key)
        self.source_lang = source_lang
        self.target_lang = target_lang
        self.max_retries = 3
        self.retry_delay = 2
        
        # Language names for better context
        self.lang_names = {
            "en": "English",
            "ar": "Arabic",
            "fr": "French",
            "es": "Spanish",
            "de": "German",
            "it": "Italian",
            "pt": "Portuguese",
            "zh": "Chinese",
            "ja": "Japanese",
            "ko": "Korean",
        }
    
    def _get_lang_name(self, code: str) -> str:
        """Get language name from code."""
        return self.lang_names.get(code, code.upper())
    
    def _preserve_placeholders(self, text: str) -> Tuple[str, Dict[str, str]]:
        """
        Extract placeholders from text and replace with placeholders.
        
        Returns:
            Tuple of (text with placeholders, mapping of placeholder to original)
        """
        # Pattern for placeholders: {0}, {name}, %(count)s, {field}, etc.
        patterns = [
            (r'\{[^}]+\}', 'PLACEHOLDER_BRACE'),  # {0}, {name}, etc.
            (r'%\([^)]+\)[sd]', 'PLACEHOLDER_PERCENT'),  # %(count)s, %(name)d
            (r'%[sd]', 'PLACEHOLDER_SIMPLE'),  # %s, %d
        ]
        
        placeholder_map = {}
        placeholder_counter = 0
        result_text = text
        
        for pattern, prefix in patterns:
            matches = re.finditer(pattern, result_text)
            for match in reversed(list(matches)):  # Reverse to maintain positions
                placeholder = f"{prefix}_{placeholder_counter}"
                placeholder_map[placeholder] = match.group(0)
                result_text = (
                    result_text[:match.start()] + 
                    placeholder + 
                    result_text[match.end():]
                )
                placeholder_counter += 1
        
        return result_text, placeholder_map
    
    def _restore_placeholders(self, text: str, placeholder_map: Dict[str, str]) -> str:
        """Restore placeholders in translated text."""
        result = text
        for placeholder, original in placeholder_map.items():
            result = result.replace(placeholder, original)
        return result
    
    def _should_translate(self, text: str) -> bool:
        """
        Determine if text should be translated.
        
        Skips:
        - Empty strings
        - Pure numbers
        - URLs
        - Code-like strings
        """
        if not text or not text.strip():
            return False
        
        text = text.strip()
        
        # Skip pure numbers
        if text.replace('.', '').replace(',', '').isdigit():
            return False
        
        # Skip URLs
        if text.startswith(('http://', 'https://', 'www.', 'ftp://')):
            return False
        
        # Skip if looks like code (contains common code patterns)
        code_patterns = [
            r'^[A-Z_]+$',  # ALL_CAPS_CONSTANTS
            r'^[a-z]+\.[a-z]+\(',  # function calls
            r'SELECT|INSERT|UPDATE|DELETE|FROM|WHERE',  # SQL keywords
        ]
        for pattern in code_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return False
        
        return True
    
    def translate_text(self, text: str, context: Optional[str] = None) -> Optional[str]:
        """
        Translate a single text using Groq API.
        
        Args:
            text: Text to translate
            context: Optional context (e.g., "DocType label", "Field label")
        
        Returns:
            Translated text or None if translation fails
        """
        if not self._should_translate(text):
            return text
        
        # Preserve placeholders
        processed_text, placeholder_map = self._preserve_placeholders(text)
        
        # Build prompt
        source_lang_name = self._get_lang_name(self.source_lang)
        target_lang_name = self._get_lang_name(self.target_lang)
        
        context_part = f"Context: {context}. " if context else ""
        prompt = f"""Translate the following {source_lang_name} text to {target_lang_name} for a business/ERP software application.

{context_part}Rules:
- Use professional, business-appropriate language
- Keep translations concise and natural
- Preserve all placeholders exactly as they appear (do not translate them)
- Do not translate code, variables, or technical terms that should remain in English
- Maintain the same tone and formality level

Text to translate: "{processed_text}"

Translation:"""
        
        for attempt in range(self.max_retries):
            try:
                response = self.client.chat.completions.create(
                    model="llama-3.1-70b-versatile",
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a professional translator specializing in business software and ERP systems. Provide accurate, concise translations."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.3,
                    max_tokens=500
                )
                
                translated = response.choices[0].message.content.strip()
                
                # Remove quotes if present
                if translated.startswith('"') and translated.endswith('"'):
                    translated = translated[1:-1]
                elif translated.startswith("'") and translated.endswith("'"):
                    translated = translated[1:-1]
                
                # Restore placeholders
                translated = self._restore_placeholders(translated, placeholder_map)
                
                return translated
                
            except Exception as e:
                logger.warning(f"Translation attempt {attempt + 1} failed: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (attempt + 1))
                else:
                    logger.error(f"Failed to translate after {self.max_retries} attempts: {text}")
                    return None
        
        return None
    
    def translate_batch(self, texts: List[Tuple[str, Optional[str]]]) -> Dict[str, Optional[str]]:
        """
        Translate a batch of texts.
        
        Args:
            texts: List of (text, context) tuples
        
        Returns:
            Dictionary mapping original text to translated text
        """
        results = {}
        for text, context in texts:
            if text in results:
                continue  # Skip duplicates in batch
            
            translated = self.translate_text(text, context)
            results[text] = translated
            time.sleep(0.1)  # Rate limiting
        
        return results


class FrappeTranslationManager:
    """Manages Frappe translation files and operations."""
    
    def __init__(self, bench_path: str = "."):
        """
        Initialize the translation manager.
        
        Args:
            bench_path: Path to Frappe bench directory
        """
        self.bench_path = Path(bench_path).resolve()
        self.apps_path = self.bench_path / "apps"
        
        if not self.apps_path.exists():
            raise ValueError(f"Apps directory not found: {self.apps_path}")
    
    def get_custom_apps(self) -> List[str]:
        """Get list of all custom apps in apps/ directory."""
        apps = []
        if not self.apps_path.exists():
            return apps
        
        for item in self.apps_path.iterdir():
            if item.is_dir() and not item.name.startswith('.'):
                # Check if it's a Frappe app (has app_name/app_name structure)
                app_translations = item / item.name / "translations"
                if app_translations.exists():
                    apps.append(item.name)
        
        return sorted(apps)
    
    def get_translations_path(self, app_name: str) -> Path:
        """Get translations directory path for an app."""
        return self.apps_path / app_name / app_name / "translations"
    
    def get_languages_json_path(self, app_name: str) -> Path:
        """Get languages.json path for an app."""
        return self.get_translations_path(app_name) / "languages.json"
    
    def read_languages_json(self, app_name: str) -> Dict:
        """Read and parse languages.json file."""
        lang_file = self.get_languages_json_path(app_name)
        
        if not lang_file.exists():
            return {}
        
        try:
            with open(lang_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error reading {lang_file}: {e}")
            return {}
    
    def update_languages_json(self, app_name: str, target_lang: str):
        """Update languages.json to include target language if missing."""
        lang_file = self.get_languages_json_path(app_name)
        languages = self.read_languages_json(app_name)
        
        # Ensure languages.json has the expected structure
        if not isinstance(languages, dict):
            languages = {}
        
        # Add target language if not present
        if target_lang not in languages:
            languages[target_lang] = {
                "lang_name": target_lang.upper(),
                "lang_code": target_lang
            }
            logger.info(f"Added {target_lang} to languages.json for {app_name}")
        
        # Ensure directory exists
        lang_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Write updated languages.json
        with open(lang_file, 'w', encoding='utf-8') as f:
            json.dump(languages, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Updated languages.json for {app_name}")
    
    def get_csv_files(self, app_name: str) -> List[Path]:
        """Get all CSV translation files for an app."""
        translations_path = self.get_translations_path(app_name)
        
        if not translations_path.exists():
            return []
        
        csv_files = list(translations_path.glob("*.csv"))
        return sorted(csv_files)
    
    def read_csv_file(self, csv_path: Path) -> List[Dict[str, str]]:
        """
        Read CSV translation file.
        
        Returns:
            List of dictionaries with keys: source, target_lang, context, etc.
        """
        rows = []
        
        if not csv_path.exists():
            return rows
        
        try:
            with open(csv_path, 'r', encoding='utf-8') as f:
                # Try to detect delimiter
                sample = f.read(1024)
                f.seek(0)
                sniffer = csv.Sniffer()
                delimiter = sniffer.sniff(sample).delimiter
                
                reader = csv.DictReader(f, delimiter=delimiter)
                fieldnames = reader.fieldnames
                
                if not fieldnames:
                    return rows
                
                for row in reader:
                    rows.append(row)
        
        except Exception as e:
            logger.error(f"Error reading CSV {csv_path}: {e}")
        
        return rows
    
    def write_csv_file(self, csv_path: Path, rows: List[Dict[str, str]], fieldnames: List[str]):
        """Write CSV translation file."""
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(csv_path, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_MINIMAL)
                writer.writeheader()
                writer.writerows(rows)
            
            logger.info(f"Updated CSV file: {csv_path}")
        
        except Exception as e:
            logger.error(f"Error writing CSV {csv_path}: {e}")
            raise
    
    def process_app_translations(
        self,
        app_name: str,
        translator: FrappeTranslationTranslator,
        target_lang: str,
        source_lang: str = "en"
    ) -> Dict[str, int]:
        """
        Process translations for a single app.
        
        Returns:
            Dictionary with stats: translated, skipped, errors
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"Processing app: {app_name}")
        logger.info(f"{'='*60}")
        
        stats = {
            'translated': 0,
            'skipped': 0,
            'errors': 0,
            'files_updated': 0
        }
        
        # Update languages.json
        self.update_languages_json(app_name, target_lang)
        
        # Get all CSV files
        csv_files = self.get_csv_files(app_name)
        
        if not csv_files:
            logger.warning(f"No CSV translation files found for {app_name}")
            return stats
        
        logger.info(f"Found {len(csv_files)} CSV file(s)")
        
        # Process each CSV file
        for csv_path in csv_files:
            logger.info(f"\nProcessing: {csv_path.name}")
            
            try:
                rows = self.read_csv_file(csv_path)
                
                if not rows:
                    logger.warning(f"Empty CSV file: {csv_path.name}")
                    continue
                
                fieldnames = list(rows[0].keys()) if rows else []
                
                if not fieldnames:
                    logger.warning(f"No fieldnames in CSV: {csv_path.name}")
                    continue
                
                # Determine source and target columns
                source_col = source_lang if source_lang in fieldnames else fieldnames[0]
                target_col = target_lang
                
                # Add target column if missing
                if target_col not in fieldnames:
                    fieldnames.append(target_col)
                
                # Collect texts to translate
                texts_to_translate = []
                row_indices_to_translate = []
                
                for idx, row in enumerate(rows):
                    source_text = row.get(source_col, '').strip()
                    target_text = row.get(target_col, '').strip()
                    
                    # Skip if target already has translation
                    if target_text:
                        stats['skipped'] += 1
                        continue
                    
                    # Skip if source is empty
                    if not source_text:
                        stats['skipped'] += 1
                        continue
                    
                    # Get context if available
                    context = row.get('context', '') or row.get('doctype', '') or ''
                    
                    texts_to_translate.append((source_text, context))
                    row_indices_to_translate.append(idx)
                
                if not texts_to_translate:
                    logger.info(f"No texts to translate in {csv_path.name}")
                    continue
                
                logger.info(f"Translating {len(texts_to_translate)} text(s)...")
                
                # Translate texts
                translations = translator.translate_batch(texts_to_translate)
                
                # Update rows with translations
                file_updated = False
                for idx, (source_text, _) in zip(row_indices_to_translate, texts_to_translate):
                    translated = translations.get(source_text)
                    
                    if translated:
                        rows[idx][target_col] = translated
                        stats['translated'] += 1
                        file_updated = True
                    else:
                        stats['errors'] += 1
                
                # Write updated CSV
                if file_updated:
                    self.write_csv_file(csv_path, rows, fieldnames)
                    stats['files_updated'] += 1
                
            except Exception as e:
                logger.error(f"Error processing {csv_path.name}: {e}")
                stats['errors'] += 1
        
        return stats


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="AI Translation Script for Frappe Apps using Groq API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Translate specific apps to Arabic
  python ai_translate.py --apps my_app custom_app --lang ar
  
  # Translate all custom apps to Arabic
  python ai_translate.py --all-apps --lang ar
  
  # Translate from English to French
  python ai_translate.py --apps my_app --lang fr --source-lang en
  
  # Specify bench path
  python ai_translate.py --apps my_app --lang ar --bench-path /path/to/bench
        """
    )
    
    parser.add_argument(
        '--apps',
        nargs='+',
        help='List of app names to translate'
    )
    
    parser.add_argument(
        '--all-apps',
        action='store_true',
        help='Auto-detect and translate all custom apps'
    )
    
    parser.add_argument(
        '--lang',
        required=True,
        help='Target language code (e.g., ar, fr, es)'
    )
    
    parser.add_argument(
        '--source-lang',
        default='en',
        help='Source language code (default: en)'
    )
    
    parser.add_argument(
        '--bench-path',
        default='.',
        help='Path to Frappe bench directory (default: current directory)'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be translated without making changes'
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if not args.apps and not args.all_apps:
        parser.error("Either --apps or --all-apps must be specified")
    
    # Get Groq API key
    api_key = os.getenv('GROQ_API_KEY')
    if not api_key:
        logger.error("ERROR: GROQ_API_KEY environment variable not set")
        logger.error("Set it with: export GROQ_API_KEY='your-api-key'")
        sys.exit(1)
    
    # Initialize manager
    try:
        manager = FrappeTranslationManager(args.bench_path)
    except ValueError as e:
        logger.error(f"ERROR: {e}")
        sys.exit(1)
    
    # Get apps to process
    if args.all_apps:
        apps = manager.get_custom_apps()
        if not apps:
            logger.error("No custom apps found in apps/ directory")
            sys.exit(1)
        logger.info(f"Auto-detected {len(apps)} app(s): {', '.join(apps)}")
    else:
        apps = args.apps
    
    # Validate apps exist
    for app in apps:
        translations_path = manager.get_translations_path(app)
        if not translations_path.exists():
            logger.warning(f"App {app} translations directory not found: {translations_path}")
    
    # Initialize translator
    translator = FrappeTranslationTranslator(
        api_key=api_key,
        source_lang=args.source_lang,
        target_lang=args.lang
    )
    
    if args.dry_run:
        logger.info("\n🔍 DRY RUN MODE - No changes will be made\n")
    
    # Process each app
    total_stats = {
        'translated': 0,
        'skipped': 0,
        'errors': 0,
        'files_updated': 0
    }
    
    for app in apps:
        if args.dry_run:
            logger.info(f"\nWould process app: {app}")
            csv_files = manager.get_csv_files(app)
            logger.info(f"Found {len(csv_files)} CSV file(s)")
            continue
        
        stats = manager.process_app_translations(
            app_name=app,
            translator=translator,
            target_lang=args.lang,
            source_lang=args.source_lang
        )
        
        for key in total_stats:
            total_stats[key] += stats[key]
    
    # Print summary
    logger.info(f"\n{'='*60}")
    logger.info("TRANSLATION SUMMARY")
    logger.info(f"{'='*60}")
    logger.info(f"Apps processed: {len(apps)}")
    logger.info(f"Texts translated: {total_stats['translated']}")
    logger.info(f"Texts skipped: {total_stats['skipped']}")
    logger.info(f"Errors: {total_stats['errors']}")
    logger.info(f"Files updated: {total_stats['files_updated']}")
    logger.info(f"\n✅ Translation complete!")
    logger.info(f"\nNext steps:")
    logger.info(f"  1. Review the translated files")
    logger.info(f"  2. git add .")
    logger.info(f"  3. git commit -m 'Add AI-generated translations for {args.lang}'")
    logger.info(f"  4. git push")


if __name__ == '__main__':
    main()

