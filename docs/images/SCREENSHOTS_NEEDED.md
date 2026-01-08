# Screenshots Needed for README

This document lists all screenshots that should be taken from notebooks and added to the README.

## Location
Save all screenshots in: `docs/images/`

## Required Screenshots

### 1. From `notebooks/02_eda.ipynb` (EDA)

#### correlation_heatmap.png
- **Cell**: The one that generates the correlation heatmap (usually matplotlib/seaborn)
- **Content**: Heatmap showing correlations between features and fraud target
- **Size**: ~800x600 pixels
- **Format**: PNG
- **How**: Run the notebook, right-click on the heatmap plot → Save Image As
- **Used in README**: Section "1. Exploratory Data Analysis"

#### fraud_by_channel.png
- **Cell**: Bar chart showing fraud rates by channel (web vs app)
- **Content**: Bar chart with fraud rate percentages
- **Size**: ~800x400 pixels
- **Format**: PNG
- **How**: Run notebook, save the channel comparison plot
- **Used in README**: Section "1. Exploratory Data Analysis"

#### fraud_by_country.png (Optional)
- **Cell**: Geographic analysis showing fraud rates by country
- **Content**: Bar chart or map showing country-wise fraud rates
- **Size**: ~800x400 pixels
- **Format**: PNG
- **How**: Run notebook, save the geographic comparison
- **Used in README**: Section "1. Exploratory Data Analysis"

### 2. From `notebooks/04_modeling.ipynb` (Model Training)

#### model_comparison.png
- **Cell**: Bar chart comparing F1-scores of all 5 models
- **Content**: Horizontal or vertical bar chart showing:
  - Logistic Regression: 0.29
  - Random Forest: 0.49
  - XGBoost: 0.50
  - LightGBM: 0.47
  - XGBoost + SMOTE: 0.82
- **Size**: ~800x500 pixels
- **Format**: PNG
- **How**: Run notebook, save the model comparison visualization
- **Used in README**: Section "3. Model Training & Selection"

#### confusion_matrix.png
- **Cell**: Confusion matrix for the best model (XGBoost + SMOTE)
- **Content**: 2x2 confusion matrix with actual vs predicted labels
- **Labels**: True Negative, False Positive, False Negative, True Positive
- **Size**: ~600x600 pixels
- **Format**: PNG
- **How**: Run notebook, save the confusion matrix heatmap
- **Used in README**: Section "3. Model Training & Selection"

#### precision_recall_curve.png
- **Cell**: PR curve showing precision-recall tradeoff
- **Content**: Line plot with Precision on Y-axis, Recall on X-axis
- **Should show**: Area under curve (AUC = 0.85)
- **Size**: ~800x600 pixels
- **Format**: PNG
- **How**: Run notebook, save the PR curve plot
- **Used in README**: Section "3. Model Training & Selection"

### 3. From Web UI (`index.html`)

#### ui_screenshot.png
- **Content**: Screenshot of the web UI showing all 4 scenario cards:
  - Safe Transaction (green)
  - Suspicious Activity (yellow)
  - High-Risk Fraud (red)
  - High-Value Purchase (blue)
- **Size**: Full browser window, ~1200x800 pixels
- **Format**: PNG
- **How**:
  1. Open index.html in browser
  2. Take screenshot (browser's built-in or OS screenshot tool)
  3. Crop to show the 4 cards clearly
- **Used in README**: Section "Quick Start" demo section

#### ui_results_example.png (Optional)
- **Content**: Screenshot showing the risk gauge and results after testing
- **Size**: ~800x600 pixels
- **Format**: PNG
- **How**:
  1. Open index.html
  2. Click "Test This Scenario" on High-Risk Fraud card
  3. Wait for results
  4. Screenshot the circular risk gauge and results
- **Used in README**: Could add to demonstrate UI functionality

## After Taking Screenshots

### Update README.md

Replace the placeholder text with actual image references:

**In Section "1. Exploratory Data Analysis"**:
```markdown
![Correlation Heatmap](docs/images/correlation_heatmap.png)
*Feature correlations showing shipping_distance_km (0.27) and amount (0.20) as top fraud indicators*

![Fraud by Channel](docs/images/fraud_by_channel.png)
*Web channel shows 4.5x higher fraud rate compared to mobile app*
```

**In Section "3. Model Training & Selection"**:
```markdown
![Model Comparison](docs/images/model_comparison.png)
*XGBoost + SMOTE significantly outperforms other models (F1=0.82 vs 0.50)*

![Confusion Matrix](docs/images/confusion_matrix.png)
*Confusion matrix showing 84% precision and 80% recall on test set*

![Precision-Recall Curve](docs/images/precision_recall_curve.png)
*PR curve with AUC=0.85, optimal for imbalanced classification*
```

**In Section "Quick Start"** (below "Try the Live System"):
```markdown
![Web UI Screenshot](docs/images/ui_screenshot.png)
*Interactive web interface with 4 pre-loaded test scenarios*
```

## File Naming Convention

- Use lowercase
- Use underscores for spaces
- Use descriptive names
- Format: `[source]_[description].png`

Examples:
- `eda_correlation_heatmap.png`
- `model_confusion_matrix.png`
- `ui_main_interface.png`

## Image Optimization (Optional)

Before committing, optionally optimize images to reduce repository size:

```bash
# Using ImageMagick (if installed)
convert input.png -quality 85 -resize 800x output.png

# Or use online tools like TinyPNG
```

Target: Keep each image under 200 KB

## Git Commands After Adding Images

```bash
# Add images
git add docs/images/*.png

# Commit
git commit -m "Add screenshots for README visualization"

# Push
git push origin main
```

## Checklist

- [ ] Run `notebooks/02_eda.ipynb` and capture correlation heatmap
- [ ] Run `notebooks/02_eda.ipynb` and capture fraud by channel chart
- [ ] Run `notebooks/04_modeling.ipynb` and capture model comparison
- [ ] Run `notebooks/04_modeling.ipynb` and capture confusion matrix
- [ ] Run `notebooks/04_modeling.ipynb` and capture PR curve
- [ ] Open `index.html` and capture UI screenshot
- [ ] Save all images to `docs/images/`
- [ ] Update README.md with actual image references
- [ ] Test images render correctly in GitHub
- [ ] Commit and push images

## Notes

- GitHub renders relative paths in README automatically
- Images will show in both GitHub web interface and local markdown viewers
- Use descriptive alt text for accessibility
- Consider adding captions below each image
