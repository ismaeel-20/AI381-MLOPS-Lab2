# Churn input drift

Evidently 0.7.23 flagged **three of five features (60%)** in the [HTML report](drift_report.html). The [experiment](../drift/drift_report.py) compares 1,200 reference records from churn_v1.csv with 500 simulated requests sampled with replacement using seed 7.

| Feature | Distance measure | Score | Drift |
|---|---|---:|---|
| tenure_months | Normalized Wasserstein | 0.980711 | Detected |
| monthly_charges | Normalized Wasserstein | 0.451233 | Detected |
| contract | Jensen–Shannon | 0.107933 | Detected |
| support_calls | Jensen–Shannon | 0.036066 | Not detected |
| internet_service | Jensen–Shannon | 0.017728 | Not detected |

The simulation multiplied tenure by 0.4 and rounded to whole months. Mean tenure fell from 35.41 to 14.24 months. Multiplying charges by 1.25 and adding random noise raised the mean from 66.74 to 79.77. Assigning month-to-month contracts to a random 30% of sampled rows increased their share from 55.08% to 69.60%. Some selected customers already had that contract. The other two features were resampled without deliberate shifts.

These scores measure differences in input distributions. The simulated requests have no observed churn outcomes, so the report cannot establish an accuracy loss. In production I would verify billing units, tenure calculations and contract mappings, then check for changes in the customer mix. Once labels arrive I would compare F1 and calibration by cohort before deciding whether to retrain.
