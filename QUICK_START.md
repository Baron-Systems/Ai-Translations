# Quick Start Guide

## 🚀 5-Minute Setup

### 1. Install Dependencies

```bash
pip install groq
```

### 2. Set API Key

```bash
export GROQ_API_KEY='your-groq-api-key'
```

### 3. Run Translation

```bash
# From your Frappe bench root directory
python ai_translate.py --apps my_app --lang ar
```

That's it! 🎉

## 📋 Common Commands

```bash
# Single app
python ai_translate.py --apps my_app --lang ar

# Multiple apps
python ai_translate.py --apps app1 app2 app3 --lang fr

# All apps
python ai_translate.py --all-apps --lang es

# Preview (dry run)
python ai_translate.py --apps my_app --lang ar --dry-run
```

## ✅ What Gets Translated

- ✅ Only **missing/empty** translations
- ✅ Never overwrites existing translations
- ✅ Preserves placeholders: `{0}`, `{name}`, `%(count)s`
- ✅ Skips code, URLs, and technical terms

## 📁 File Locations

Script expects Frappe structure:
```
bench/
└── apps/
    └── my_app/
        └── my_app/
            └── translations/
                ├── languages.json
                └── *.csv
```

## 🔗 Next Steps

1. Review translated files
2. `git add .`
3. `git commit -m "Add AI translations"`
4. `git push`

For detailed documentation, see [README.md](README.md)

