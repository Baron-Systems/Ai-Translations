# AI Translation Script for Frappe Apps

A production-grade Python script that automatically translates Frappe app translation files using Groq API, following Frappe's official translation standards.

## 🎯 Features

- ✅ **Frappe-Compatible**: Follows official Frappe translation workflow
- ✅ **Multi-App Support**: Process single or multiple apps at once
- ✅ **Smart Translation**: Only translates missing/empty translations (never overwrites existing)
- ✅ **Groq AI Integration**: Uses Groq API for high-quality translations
- ✅ **Placeholder Preservation**: Maintains `{0}`, `{name}`, `%(count)s` placeholders
- ✅ **Auto Language Management**: Updates `languages.json` automatically
- ✅ **Error Handling**: Robust retry logic and edge case handling
- ✅ **Git Ready**: Outputs clean CSV files ready for version control

## 📋 Prerequisites

1. **Frappe Bench** with custom apps installed
2. **Python 3.7+**
3. **Groq API Key** (get one at https://console.groq.com/)

## 🚀 Installation

1. **Clone or download this script** to your Frappe bench directory:

```bash
cd /path/to/your/bench
# Place ai_translate.py in the bench root or a scripts directory
```

2. **Install dependencies**:

```bash
pip install -r requirements.txt
```

3. **Set your Groq API key**:

```bash
export GROQ_API_KEY='your-groq-api-key-here'
```

Or add it to your `.bashrc` or `.zshrc`:

```bash
echo 'export GROQ_API_KEY="your-groq-api-key-here"' >> ~/.bashrc
source ~/.bashrc
```

## 📖 Usage

### Basic Usage

**Translate specific apps to Arabic:**

```bash
python ai_translate.py --apps my_app custom_app --lang ar
```

**Translate all custom apps to Arabic:**

```bash
python ai_translate.py --all-apps --lang ar
```

**Translate to French:**

```bash
python ai_translate.py --apps my_app --lang fr
```

**Translate from English to any language:**

```bash
python ai_translate.py --apps my_app --lang es --source-lang en
```

**Specify custom bench path:**

```bash
python ai_translate.py --apps my_app --lang ar --bench-path /path/to/bench
```

**Dry run (see what would be translated without making changes):**

```bash
python ai_translate.py --apps my_app --lang ar --dry-run
```

### Command Line Options

```
--apps APP1 APP2 ...    List of app names to translate
--all-apps             Auto-detect and translate all custom apps
--lang LANG            Target language code (required, e.g., ar, fr, es)
--source-lang LANG     Source language code (default: en)
--bench-path PATH      Path to Frappe bench directory (default: current directory)
--dry-run              Show what would be translated without making changes
```

## 🏗️ How It Works

### Frappe Translation Workflow

This script follows Frappe's official translation process:

1. **Translation Files Location**: 
   - `apps/<app_name>/<app_name>/translations/`

2. **File Structure**:
   - `languages.json` - Language metadata
   - `*.csv` - Translation strings (source → target mappings)

3. **Translation Process**:
   - Reads existing CSV files
   - Identifies missing translations (empty target cells)
   - Translates only missing entries
   - Updates `languages.json` to include target language
   - Writes clean, valid CSV files

### Translation Logic

The script:

- ✅ **Only translates missing translations** - Never overwrites existing human translations
- ✅ **Preserves placeholders** - Maintains `{0}`, `{name}`, `%(count)s`, etc.
- ✅ **Skips code/URLs** - Doesn't translate technical terms, URLs, or code
- ✅ **Business-friendly** - Uses professional, ERP-appropriate language
- ✅ **Context-aware** - Uses context hints when available (DocType, Field, etc.)

### Supported Translation Targets

The script translates all Frappe translatable strings:

- DocType labels
- Field labels
- Section Breaks
- Button labels
- Workspace labels
- Reports
- Custom Pages
- Messages wrapped with `_("Text")` or `__("Text")`

## 📁 Project Structure

```
bench/
├── apps/
│   ├── my_app/
│   │   └── my_app/
│   │       └── translations/
│   │           ├── languages.json
│   │           ├── en.csv
│   │           └── ...
│   └── custom_app/
│       └── custom_app/
│           └── translations/
│               ├── languages.json
│               └── ...
└── ai_translate.py
```

## 🔧 Integration with Frappe Bench Commands

This script works alongside Frappe's official translation commands:

### Before Running (Optional)

If you need to extract new translatable strings:

```bash
bench get-app-translations my_app
bench update-translations my_app
```

### After Running

The script outputs clean CSV files ready for:

```bash
git add .
git commit -m "Add AI-generated translations for ar"
git push
```

## 🌍 Supported Languages

The script supports translation to any language code. Common examples:

- `ar` - Arabic
- `fr` - French
- `es` - Spanish
- `de` - German
- `it` - Italian
- `pt` - Portuguese
- `zh` - Chinese
- `ja` - Japanese
- `ko` - Korean

## ⚙️ Configuration

### Environment Variables

- `GROQ_API_KEY` (required) - Your Groq API key

### Translation Settings

The script uses:
- **Model**: `llama-3.1-70b-versatile` (Groq)
- **Temperature**: 0.3 (for consistent translations)
- **Max Retries**: 3 attempts with exponential backoff
- **Rate Limiting**: 0.1s delay between requests

## 🛡️ Error Handling

The script handles:

- ✅ Duplicate source strings
- ✅ Same source string in different contexts
- ✅ CSV encoding (UTF-8)
- ✅ Commas and quotes inside strings
- ✅ Long texts (chunking for API limits)
- ✅ API failures with retry logic
- ✅ Rate limiting
- ✅ Missing files/directories

## 📊 Output

After execution, you'll see:

```
============================================================
TRANSLATION SUMMARY
============================================================
Apps processed: 2
Texts translated: 145
Texts skipped: 23
Errors: 0
Files updated: 8

✅ Translation complete!

Next steps:
  1. Review the translated files
  2. git add .
  3. git commit -m 'Add AI-generated translations for ar'
  4. git push
```

## 🔍 Troubleshooting

### "GROQ_API_KEY environment variable not set"

```bash
export GROQ_API_KEY='your-api-key'
```

### "Apps directory not found"

Make sure you're running from the bench root or specify `--bench-path`:

```bash
python ai_translate.py --apps my_app --lang ar --bench-path /path/to/bench
```

### "No CSV translation files found"

Run Frappe's translation extraction first:

```bash
bench get-app-translations my_app
bench update-translations my_app
```

### Translation Quality Issues

- Review translated files manually
- The script never overwrites existing translations
- You can re-run to fill in any missed translations

## 🚫 Restrictions & Best Practices

### What This Script Does NOT Do

- ❌ Real-time translation
- ❌ Background jobs
- ❌ Modifying Frappe core
- ❌ Storing translations outside `/translations`

### Best Practices

1. **Review Before Committing**: Always review AI-generated translations
2. **Version Control**: Commit translations to git for tracking
3. **One-Time Use**: This is designed for one-time or occasional use
4. **Production Ready**: Outputs are production-grade and follow Frappe standards

## 📝 Example Workflow

```bash
# 1. Extract translatable strings (if needed)
bench get-app-translations my_app
bench update-translations my_app

# 2. Set API key
export GROQ_API_KEY='your-key'

# 3. Run translation
python ai_translate.py --apps my_app --lang ar

# 4. Review changes
git diff apps/my_app/my_app/translations/

# 5. Commit and push
git add .
git commit -m "Add AI-generated Arabic translations"
git push
```

## 🔐 Security

- Never commit your `GROQ_API_KEY` to version control
- Use environment variables or secure secret management
- Review translations before deploying to production

## 📄 License

This script is provided as-is for use with Frappe Framework applications.

## 🤝 Contributing

For issues or improvements, please ensure:
- Script follows Frappe translation standards
- Error handling is robust
- Code is production-ready

## 📚 References

- [Frappe Translation Documentation](https://docs.frappe.io/framework/user/en/translations#step-4-update-languagesjson)
- [Groq API Documentation](https://console.groq.com/docs)

---

**Note**: This script is designed for one-time execution and version-controlled translations in production Frappe/ERPNext environments.

