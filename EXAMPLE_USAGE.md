# Example Usage Scenarios

## Scenario 1: Translate Single App to Arabic

```bash
# Set API key
export GROQ_API_KEY='your-groq-api-key'

# Navigate to bench directory
cd /path/to/your/frappe-bench

# Run translation
python ai_translate.py --apps my_custom_app --lang ar
```

**Output:**
- Updates `apps/my_custom_app/my_custom_app/translations/languages.json`
- Translates all missing entries in CSV files
- Creates/updates `ar.csv` or adds `ar` column to existing CSVs

## Scenario 2: Translate Multiple Apps

```bash
python ai_translate.py --apps app1 app2 app3 --lang fr
```

This will process all three apps independently, translating English to French.

## Scenario 3: Auto-Detect All Custom Apps

```bash
python ai_translate.py --all-apps --lang es
```

The script will:
1. Scan `apps/` directory
2. Find all apps with `translations/` folders
3. Process each app sequentially

## Scenario 4: Dry Run (Preview)

Before making actual changes, preview what would be translated:

```bash
python ai_translate.py --apps my_app --lang ar --dry-run
```

This shows:
- Which apps would be processed
- How many CSV files found
- How many texts would be translated
- **No files are modified**

## Scenario 5: Custom Bench Path

If the script is not in the bench root:

```bash
python /path/to/ai_translate.py \
  --apps my_app \
  --lang ar \
  --bench-path /path/to/frappe-bench
```

## Scenario 6: Complete Workflow

```bash
# 1. Extract new translatable strings (if needed)
bench get-app-translations my_app
bench update-translations my_app

# 2. Set API key
export GROQ_API_KEY='your-key'

# 3. Preview what will be translated
python ai_translate.py --apps my_app --lang ar --dry-run

# 4. Run actual translation
python ai_translate.py --apps my_app --lang ar

# 5. Review changes
git status
git diff apps/my_app/my_app/translations/

# 6. Commit
git add apps/my_app/my_app/translations/
git commit -m "Add AI-generated Arabic translations for my_app"
git push
```

## Scenario 7: Translate to Multiple Languages

Run the script multiple times for different languages:

```bash
# Arabic
python ai_translate.py --apps my_app --lang ar

# French
python ai_translate.py --apps my_app --lang fr

# Spanish
python ai_translate.py --apps my_app --lang es
```

Each run only translates missing entries, so it's safe to run multiple times.

## Expected File Changes

After running the script, you'll see changes like:

### languages.json (before)
```json
{
  "en": {
    "lang_name": "English",
    "lang_code": "en"
  }
}
```

### languages.json (after)
```json
{
  "en": {
    "lang_name": "English",
    "lang_code": "en"
  },
  "ar": {
    "lang_name": "AR",
    "lang_code": "ar"
  }
}
```

### CSV File (before)
```csv
source,en,context
"Customer Name","Customer Name","DocType"
"Save","Save","Button"
```

### CSV File (after)
```csv
source,en,ar,context
"Customer Name","Customer Name","اسم العميل","DocType"
"Save","Save","حفظ","Button"
```

## Troubleshooting Examples

### Issue: "No CSV translation files found"

**Solution:**
```bash
# First extract translatable strings
bench get-app-translations my_app
bench update-translations my_app

# Then run translation
python ai_translate.py --apps my_app --lang ar
```

### Issue: "Apps directory not found"

**Solution:**
```bash
# Make sure you're in the bench root or specify path
cd /path/to/frappe-bench
python ai_translate.py --apps my_app --lang ar

# OR specify bench path
python ai_translate.py --apps my_app --lang ar --bench-path /path/to/frappe-bench
```

### Issue: API Rate Limiting

The script includes automatic retries and rate limiting. If you encounter issues:

1. Check your Groq API quota
2. The script automatically waits between requests
3. For large apps, the script processes sequentially to avoid rate limits

