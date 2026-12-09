"""Read-only, allowlisted presentation tables. No research algorithms imported."""
from pathlib import Path
import hashlib, json
import pandas as pd

# source, public columns (no identifiers or raw API responses)
TABLES = {
 'development': ('data/processed/market_observations.parquet', 'observation_time outcome_up up_price down_price'),
 'holdout': ('reports/phase7/holdout.parquet', 'observation_time outcome_up up_price down_price'),
 'models': ('reports/phase4/model_metrics.csv', 'split model samples accuracy brier_score log_loss roc_auc'),
 'holdout_models': ('reports/phase7/prediction_metrics.csv', 'model samples accuracy brier_score log_loss roc_auc'),
 'eligibility': ('reports/phase5/eligibility.csv', 'model brier log_loss gap_vs_market eligible'),
 'uncertainty': ('reports/phase5/candidate_sets.parquet', 'observation_time p_lower p_mean p_upper range_width within_entropy between_entropy direction_disagreement'),
 'decisions': ('reports/phase6/decision_summary.csv', 'fee rule markets up down abstain participation action_disagreement_vs_ensemble total_simulated_payoff abstain_forgone_ensemble abstain_avoided_ensemble_loss'),
 'sensitivity': ('reports/phase6/model_sensitivity.csv', 'removed remaining rule markets changed change_rate participation'),
 'backtest': ('reports/phase7_1/backtest_summary_harmonized.csv', 'fee rule markets up down abstain participation action_disagreement_vs_ensemble total_simulated_payoff mean_payoff_per_market mean_payoff_per_active max_drawdown payoff_std downside_deviation loss_market_rate abstain_forgone_ensemble abstain_avoided_ensemble_loss policy_minus_ensemble'),
 'regimes': ('reports/phase7/regimes.csv', 'regime_type regime fee rule markets participation mean_payoff total_payoff'),
 'coverage': ('reports/phase7_1/coverage.csv', 'block observed eligible_markets excluded_short_segments eligible_segments total_segments coverage_observed possible_blocks coverage_expected'),
 'statistics': ('reports/phase7_1/paired_bootstrap_segmented.csv', 'fee rule reference block full_mean mean lower upper status eligible_markets coverage_observed coverage_expected'),
 'rejections': ('reports/phase7_1/rejection_reasons.csv', 'reason markets'),
 'original_bootstrap': ('reports/phase7/paired_bootstrap.csv', 'fee rule reference block mean lower upper status'),
 'payoff_path': ('reports/phase7/backtest_results.parquet', 'observation_time fee rule payoff'),
}

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def read_source(root, key):
    relative, columns = TABLES[key]
    path = Path(root)/relative
    df = pd.read_parquet(path) if path.suffix=='.parquet' else pd.read_csv(path)
    required=columns.split()
    if not set(required)<=set(df): raise ValueError(f'{key}: missing columns {set(required)-set(df)}')
    return df[required].copy()

class Catalog:
    def __init__(self, root):
        self.root=Path(root)
        self.manifest=json.loads((self.root/'manifest.json').read_text())
        if self.manifest.get('schema_version')!=1: raise ValueError('Unsupported snapshot schema')
    def table(self,key):
        if key not in TABLES: raise KeyError(key)
        meta=self.manifest['tables'][key]
        path=self.root/(key+'.csv')
        if sha(path)!=meta['sha256']: raise ValueError(f'Checksum mismatch: {key}')
        df=pd.read_csv(path)
        if len(df)!=meta['rows'] or list(df)!=meta['columns']: raise ValueError(f'Schema mismatch: {key}')
        return df
    def evidence(self,key):
        return {'source':TABLES[key][0], 'snapshot_sha256':self.manifest['tables'][key]['sha256'], 'rows':self.manifest['tables'][key]['rows'], 'stage':'post-hoc supplementary' if key in ['statistics','coverage','rejections','backtest'] else 'historical research'}
