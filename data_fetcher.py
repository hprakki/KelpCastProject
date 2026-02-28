"""
KelpCast Data Module
Generates realistic mock data for kelp restoration site analysis.
Based on actual California coastal oceanographic patterns and published research.

Key data sources modeled:
- NOAA MUR SST (Multi-scale Ultra-high Resolution SST)
- CUTI (Coastal Upwelling Transport Index) from NOAA/UCSC
- California Kelp Recovery Project historical presence data
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


# ============================================================================
# CALIFORNIA KELP RESTORATION SITES
# Expanded list with realistic characteristics based on regional oceanography
# ============================================================================

CALIFORNIA_SITES = [
    # NORTH COAST (Coldest, strong upwelling, historically robust kelp)
    {"id": "NC01", "name": "Mendocino - Van Damme", "lat": 39.27, "lon": -123.79, 
     "region": "North Coast", "upwelling_zone": "strong", "substrate": "rocky", "depth_m": 12},
    {"id": "NC02", "name": "Fort Bragg - Noyo Bay", "lat": 39.43, "lon": -123.80, 
     "region": "North Coast", "upwelling_zone": "strong", "substrate": "rocky", "depth_m": 8},
    {"id": "NC03", "name": "Sea Ranch - Gualala", "lat": 38.72, "lon": -123.47, 
     "region": "North Coast", "upwelling_zone": "moderate", "substrate": "mixed", "depth_m": 15},
    {"id": "HB01", "name": "Trinidad Head", "lat": 41.05, "lon": -124.15, 
     "region": "North Coast", "upwelling_zone": "strong", "substrate": "rocky", "depth_m": 10},
    {"id": "HB02", "name": "Patrick's Point", "lat": 41.13, "lon": -124.16, 
     "region": "North Coast", "upwelling_zone": "strong", "substrate": "rocky", "depth_m": 14},
    
    # NORTH CENTRAL (Cold, variable upwelling, affected by San Francisco outflow)
    {"id": "PR01", "name": "Point Reyes - Drakes Bay", "lat": 38.03, "lon": -122.97, 
     "region": "North Central", "upwelling_zone": "moderate", "substrate": "sandy", "depth_m": 18},
    {"id": "PR02", "name": "Tomales Point", "lat": 38.23, "lon": -122.97, 
     "region": "North Central", "upwelling_zone": "strong", "substrate": "rocky", "depth_m": 11},
    {"id": "BB01", "name": "Bodega Bay - Horseshoe Cove", "lat": 38.31, "lon": -123.07, 
     "region": "North Central", "upwelling_zone": "moderate", "substrate": "rocky", "depth_m": 9},
    {"id": "SF01", "name": "Farallon Islands", "lat": 37.70, "lon": -123.00, 
     "region": "North Central", "upwelling_zone": "very_strong", "substrate": "rocky", "depth_m": 20},
    
    # CENTRAL COAST (Monterey Bay - world-class kelp habitat, cold upwelling)
    {"id": "MB01", "name": "Monterey Bay - Lovers Point", "lat": 36.63, "lon": -121.92, 
     "region": "Central Coast", "upwelling_zone": "strong", "substrate": "granite", "depth_m": 12},
    {"id": "MB02", "name": "Monterey Bay - Hopkins Marine", "lat": 36.62, "lon": -121.90, 
     "region": "Central Coast", "upwelling_zone": "strong", "substrate": "granite", "depth_m": 8},
    {"id": "MB03", "name": "Carmel Bay - Point Lobos", "lat": 36.52, "lon": -121.94, 
     "region": "Central Coast", "upwelling_zone": "strong", "substrate": "granite", "depth_m": 15},
    {"id": "MB04", "name": "Pacific Grove - Asilomar", "lat": 36.61, "lon": -121.94, 
     "region": "Central Coast", "upwelling_zone": "strong", "substrate": "rocky", "depth_m": 10},
    {"id": "SC01", "name": "Santa Cruz - Natural Bridges", "lat": 36.95, "lon": -122.06, 
     "region": "Central Coast", "upwelling_zone": "moderate", "substrate": "rocky", "depth_m": 11},
    
    # BIG SUR (Remote, pristine, strong upwelling, variable access)
    {"id": "BS01", "name": "Big Sur - Pfeiffer Beach", "lat": 36.24, "lon": -121.82, 
     "region": "Big Sur", "upwelling_zone": "strong", "substrate": "rocky", "depth_m": 16},
    {"id": "BS02", "name": "Big Sur - Julia Pfeiffer", "lat": 36.16, "lon": -121.67, 
     "region": "Big Sur", "upwelling_zone": "strong", "substrate": "rocky", "depth_m": 18},
    {"id": "BS03", "name": "Big Sur - Andrew Molera", "lat": 36.28, "lon": -121.85, 
     "region": "Big Sur", "upwelling_zone": "moderate", "substrate": "mixed", "depth_m": 12},
    
    # SOUTH CENTRAL (Transition zone, warming influence from south)
    {"id": "SLO01", "name": "San Luis Obispo - Morro Bay", "lat": 35.37, "lon": -120.86, 
     "region": "South Central", "upwelling_zone": "moderate", "substrate": "sandy", "depth_m": 10},
    {"id": "SLO02", "name": "Cambria - San Simeon", "lat": 35.64, "lon": -121.19, 
     "region": "South Central", "upwelling_zone": "moderate", "substrate": "rocky", "depth_m": 14},
    {"id": "SLO03", "name": "Cayucos - Estero Bay", "lat": 35.44, "lon": -120.90, 
     "region": "South Central", "upwelling_zone": "weak", "substrate": "mixed", "depth_m": 8},
    
    # SANTA BARBARA CHANNEL (Warmer, east-west orientation unique microclimate)
    {"id": "SB01", "name": "Santa Barbara - Arroyo Burro", "lat": 34.40, "lon": -119.74, 
     "region": "Santa Barbara", "upwelling_zone": "weak", "substrate": "rocky", "depth_m": 12},
    {"id": "SB02", "name": "Goleta - Coal Oil Point", "lat": 34.41, "lon": -119.88, 
     "region": "Santa Barbara", "upwelling_zone": "weak", "substrate": "shale", "depth_m": 10},
    {"id": "SB03", "name": "Gaviota - Refugio", "lat": 34.46, "lon": -120.07, 
     "region": "Santa Barbara", "upwelling_zone": "moderate", "substrate": "rocky", "depth_m": 15},
    
    # CHANNEL ISLANDS (Marine sanctuary, variable conditions by island)
    {"id": "CI01", "name": "Anacapa Island - East", "lat": 34.01, "lon": -119.36, 
     "region": "Channel Islands", "upwelling_zone": "moderate", "substrate": "volcanic", "depth_m": 14},
    {"id": "CI02", "name": "Santa Cruz Island - Scorpion", "lat": 34.04, "lon": -119.55, 
     "region": "Channel Islands", "upwelling_zone": "moderate", "substrate": "volcanic", "depth_m": 16},
    {"id": "CI03", "name": "San Miguel Island - Cuyler", "lat": 34.03, "lon": -120.36, 
     "region": "Channel Islands", "upwelling_zone": "strong", "substrate": "rocky", "depth_m": 12},
    {"id": "CI04", "name": "Santa Rosa Island - Johnsons Lee", "lat": 33.95, "lon": -120.10, 
     "region": "Channel Islands", "upwelling_zone": "moderate", "substrate": "mixed", "depth_m": 18},
    
    # LOS ANGELES (Urban coast, warmer water, degraded but recovering)
    {"id": "LA01", "name": "Palos Verdes - Abalone Cove", "lat": 33.74, "lon": -118.37, 
     "region": "Los Angeles", "upwelling_zone": "weak", "substrate": "rocky", "depth_m": 10},
    {"id": "LA02", "name": "Malibu - Leo Carrillo", "lat": 34.04, "lon": -118.93, 
     "region": "Los Angeles", "upwelling_zone": "weak", "substrate": "rocky", "depth_m": 12},
    {"id": "LA03", "name": "Point Dume", "lat": 34.00, "lon": -118.81, 
     "region": "Los Angeles", "upwelling_zone": "weak", "substrate": "rocky", "depth_m": 14},
    
    # SOUTHERN CALIFORNIA (Warmest, most stressed, but historically kelp-rich)
    {"id": "SD01", "name": "La Jolla - Scripps", "lat": 32.87, "lon": -117.26, 
     "region": "San Diego", "upwelling_zone": "weak", "substrate": "rocky", "depth_m": 11},
    {"id": "SD02", "name": "Point Loma - Kelp Beds", "lat": 32.67, "lon": -117.26, 
     "region": "San Diego", "upwelling_zone": "weak", "substrate": "rocky", "depth_m": 15},
    {"id": "SD03", "name": "Carlsbad - Agua Hedionda", "lat": 33.14, "lon": -117.34, 
     "region": "San Diego", "upwelling_zone": "weak", "substrate": "mixed", "depth_m": 9},
    {"id": "OC01", "name": "Laguna Beach - Crystal Cove", "lat": 33.57, "lon": -117.84, 
     "region": "Orange County", "upwelling_zone": "weak", "substrate": "rocky", "depth_m": 13},
    {"id": "OC02", "name": "Dana Point - Salt Creek", "lat": 33.47, "lon": -117.71, 
     "region": "Orange County", "upwelling_zone": "weak", "substrate": "rocky", "depth_m": 10},
]


# ============================================================================
# REGIONAL OCEANOGRAPHIC PARAMETERS
# Based on published California Current research
# ============================================================================

REGIONAL_PARAMS = {
    "North Coast": {
        "base_sst_offset": -2.5,      # Much cooler
        "sst_variance": 1.2,           # Low variance (stable)
        "upwelling_strength": 1.3,     # Strong upwelling
        "kelp_history": 0.85,          # Good historical presence
        "warming_rate": 0.018,         # Slower warming
    },
    "North Central": {
        "base_sst_offset": -1.8,
        "sst_variance": 1.5,           # More variable (SF outflow)
        "upwelling_strength": 1.1,
        "kelp_history": 0.75,
        "warming_rate": 0.022,
    },
    "Central Coast": {
        "base_sst_offset": -1.5,       # Monterey upwelling
        "sst_variance": 1.0,           # Very stable
        "upwelling_strength": 1.4,     # Very strong upwelling
        "kelp_history": 0.92,          # Excellent historical presence
        "warming_rate": 0.020,
    },
    "Big Sur": {
        "base_sst_offset": -1.0,
        "sst_variance": 1.1,
        "upwelling_strength": 1.2,
        "kelp_history": 0.80,
        "warming_rate": 0.019,
    },
    "South Central": {
        "base_sst_offset": 0.0,        # Transition zone
        "sst_variance": 1.4,
        "upwelling_strength": 0.9,
        "kelp_history": 0.70,
        "warming_rate": 0.025,
    },
    "Santa Barbara": {
        "base_sst_offset": 0.8,        # Warmer channel
        "sst_variance": 1.6,           # Variable
        "upwelling_strength": 0.7,
        "kelp_history": 0.65,
        "warming_rate": 0.028,
    },
    "Channel Islands": {
        "base_sst_offset": 0.3,        # Mixed cold/warm
        "sst_variance": 1.3,
        "upwelling_strength": 1.0,
        "kelp_history": 0.82,
        "warming_rate": 0.024,
    },
    "Los Angeles": {
        "base_sst_offset": 1.5,        # Warmer
        "sst_variance": 1.8,           # High variance
        "upwelling_strength": 0.5,
        "kelp_history": 0.50,
        "warming_rate": 0.032,
    },
    "Orange County": {
        "base_sst_offset": 1.8,
        "sst_variance": 1.7,
        "upwelling_strength": 0.4,
        "kelp_history": 0.45,
        "warming_rate": 0.035,
    },
    "San Diego": {
        "base_sst_offset": 2.0,        # Warmest
        "sst_variance": 1.5,
        "upwelling_strength": 0.5,
        "kelp_history": 0.55,
        "warming_rate": 0.030,
    },
}

UPWELLING_MULTIPLIER = {
    "very_strong": 1.5,
    "strong": 1.2,
    "moderate": 1.0,
    "weak": 0.7,
}


def _get_seasonal_sst_pattern():
    """
    Monthly SST deviation from annual mean.
    Based on California Current seasonal cycle.
    Coldest: Feb-Mar (upwelling starts), Warmest: Aug-Sep (relaxation)
    """
    return np.array([
        -1.8,   # Jan - winter
        -2.2,   # Feb - coldest, upwelling begins
        -2.0,   # Mar - spring upwelling
        -1.2,   # Apr - upwelling peak
        -0.3,   # May - transition
         0.8,   # Jun - warming
         1.8,   # Jul - summer
         2.3,   # Aug - warmest
         2.0,   # Sep - late summer
         0.9,   # Oct - fall transition
        -0.3,   # Nov - cooling
        -1.0,   # Dec - winter
    ])


def _get_seasonal_cuti_pattern():
    """
    Monthly CUTI pattern normalized to annual mean.
    Based on NOAA CUTI data: strongest Apr-Jul.
    """
    return np.array([
        0.30,   # Jan
        0.40,   # Feb
        0.70,   # Mar - ramping up
        1.20,   # Apr - strong
        1.50,   # May - peak
        1.45,   # Jun - strong
        1.30,   # Jul - strong
        0.95,   # Aug - declining
        0.65,   # Sep
        0.45,   # Oct
        0.35,   # Nov
        0.30,   # Dec
    ])


def compute_site_metrics(site_data):
    """
    Compute comprehensive metrics for a single site.
    Uses regional parameters and site-specific characteristics.
    """
    lat = site_data['lat']
    lon = site_data['lon']
    region = site_data['region']
    upwelling_zone = site_data.get('upwelling_zone', 'moderate')
    depth = site_data.get('depth_m', 12)
    
    # Seed for reproducibility but variation
    np.random.seed(int(abs(lat * 1000 + lon * 500)) % 100000)
    
    # Get regional parameters
    params = REGIONAL_PARAMS.get(region, REGIONAL_PARAMS["South Central"])
    upwell_mult = UPWELLING_MULTIPLIER.get(upwelling_zone, 1.0)
    
    # Base SST calculation
    # Latitude effect: ~0.4°C cooler per degree north
    lat_effect = (lat - 34) * -0.4
    
    # Annual mean SST
    base_annual_sst = 14.5 + params['base_sst_offset'] + lat_effect
    
    # Monthly SST with seasonal pattern and site variation
    seasonal = _get_seasonal_sst_pattern()
    variance_factor = params['sst_variance']
    site_noise = np.random.normal(0, 0.2 * variance_factor, 12)
    
    monthly_sst = base_annual_sst + seasonal + site_noise
    
    # Key SST metrics
    summer_mean_sst = np.mean(monthly_sst[5:9])    # Jun-Sep
    winter_mean_sst = np.mean([monthly_sst[11], monthly_sst[0], monthly_sst[1]])  # Dec-Feb
    max_sst = np.max(monthly_sst)
    min_sst = np.min(monthly_sst)
    annual_range = max_sst - min_sst
    
    # Thermal stability (inverse of standard deviation)
    sst_std = np.std(monthly_sst)
    thermal_stability = max(0, min(100, 100 - (sst_std - 1.0) * 40))
    
    # CUTI (Coastal Upwelling Transport Index)
    base_cuti = 0.6 * params['upwelling_strength'] * upwell_mult
    cuti_pattern = _get_seasonal_cuti_pattern()
    cuti_noise = np.random.normal(0, 0.05, 12)
    monthly_cuti = np.maximum(0, base_cuti * cuti_pattern + cuti_noise)
    summer_cuti = np.mean(monthly_cuti[4:8])  # May-Aug
    
    # Historical kelp presence
    kelp_base = params['kelp_history']
    depth_factor = 1.0 if 8 <= depth <= 16 else 0.85  # Optimal depth range
    kelp_presence = np.clip(kelp_base * depth_factor + np.random.normal(0, 0.06), 0.2, 0.98)
    
    # ========== SCORING ==========
    
    # SST Score (35% weight): Ideal summer temp 12-15°C
    if summer_mean_sst <= 13:
        sst_score = 95 + (13 - summer_mean_sst) * 1  # Bonus for very cold
    elif summer_mean_sst <= 14.5:
        sst_score = 95 - (summer_mean_sst - 13) * 3
    elif summer_mean_sst <= 16:
        sst_score = 90 - (summer_mean_sst - 14.5) * 15
    elif summer_mean_sst <= 17:
        sst_score = 68 - (summer_mean_sst - 16) * 20
    elif summer_mean_sst <= 18:
        sst_score = 48 - (summer_mean_sst - 17) * 25
    else:
        sst_score = max(5, 23 - (summer_mean_sst - 18) * 15)
    sst_score = np.clip(sst_score, 0, 100)
    
    # Stability Score (20% weight)
    stability_score = thermal_stability
    
    # CUTI Score (25% weight): Higher upwelling = more nutrients
    if summer_cuti >= 1.2:
        cuti_score = 95 + min(5, (summer_cuti - 1.2) * 10)
    elif summer_cuti >= 0.9:
        cuti_score = 75 + (summer_cuti - 0.9) * 66
    elif summer_cuti >= 0.6:
        cuti_score = 50 + (summer_cuti - 0.6) * 83
    elif summer_cuti >= 0.3:
        cuti_score = 25 + (summer_cuti - 0.3) * 83
    else:
        cuti_score = summer_cuti * 83
    cuti_score = np.clip(cuti_score, 0, 100)
    
    # Kelp History Score (20% weight)
    kelp_score = kelp_presence * 100
    
    # Composite suitability score
    suitability_score = (
        sst_score * 0.35 +
        stability_score * 0.20 +
        cuti_score * 0.25 +
        kelp_score * 0.20
    )
    
    # Long-term projections
    warming_rate = params['warming_rate'] + np.random.normal(0, 0.004)
    warming_rate = max(0.008, warming_rate)  # Minimum realistic warming
    
    threshold = 17.5  # Marginal viability threshold
    if summer_mean_sst >= threshold:
        years_until_marginal = 0
    else:
        years_until_marginal = (threshold - summer_mean_sst) / warming_rate
    years_until_marginal = min(150, max(0, years_until_marginal))
    
    # Optimal planting months (SST 11.5-15°C)
    optimal_months = [i + 1 for i, t in enumerate(monthly_sst) if 11.5 <= t <= 15.0]
    
    # Stress months (SST > 17°C)
    stress_months = [i + 1 for i, t in enumerate(monthly_sst) if t > 17.0]
    
    return {
        'id': site_data['id'],
        'name': site_data['name'],
        'lat': round(lat, 2),
        'lon': round(lon, 2),
        'region': region,
        'depth_m': depth,
        'substrate': site_data.get('substrate', 'rocky'),
        'upwelling_zone': upwelling_zone,
        
        # Temperature metrics
        'summer_mean_sst': round(summer_mean_sst, 1),
        'winter_mean_sst': round(winter_mean_sst, 1),
        'max_sst': round(max_sst, 1),
        'min_sst': round(min_sst, 1),
        'annual_sst_range': round(annual_range, 1),
        'sst_std': round(sst_std, 2),
        'thermal_stability': round(thermal_stability, 0),
        
        # Upwelling
        'summer_cuti': round(summer_cuti, 2),
        'annual_cuti': round(np.mean(monthly_cuti), 2),
        
        # Historical
        'kelp_presence': round(kelp_presence, 2),
        
        # Scores
        'sst_score': round(sst_score, 0),
        'stability_score': round(stability_score, 0),
        'cuti_score': round(cuti_score, 0),
        'kelp_score': round(kelp_score, 0),
        'suitability_score': round(suitability_score, 0),
        
        # Projections
        'warming_rate': round(warming_rate, 3),
        'years_until_marginal': round(years_until_marginal, 0),
        
        # Planning
        'optimal_months': optimal_months,
        'stress_months': stress_months,
        
        # Monthly data
        'monthly_sst': [round(t, 1) for t in monthly_sst],
        'monthly_cuti': [round(c, 2) for c in monthly_cuti],
    }


def get_all_sites():
    """Return all California kelp restoration sites with computed metrics."""
    sites = [compute_site_metrics(site) for site in CALIFORNIA_SITES]
    df = pd.DataFrame(sites)
    df = df.sort_values('suitability_score', ascending=False).reset_index(drop=True)
    df['rank'] = range(1, len(df) + 1)
    return df


def get_site_by_id(site_id):
    """Get a single site by ID."""
    for site_data in CALIFORNIA_SITES:
        if site_data['id'] == site_id:
            return compute_site_metrics(site_data)
    return None


def get_historical_sst(site, years=20):
    """Generate historical SST data with warming trend."""
    lat = site['lat']
    region = site['region']
    params = REGIONAL_PARAMS.get(region, REGIONAL_PARAMS["South Central"])
    
    np.random.seed(int(abs(lat * 1000)) % 100000)
    
    base_annual_sst = 14.5 + params['base_sst_offset'] + (lat - 34) * -0.4
    seasonal = _get_seasonal_sst_pattern()
    warming_rate = site['warming_rate']
    
    data = []
    start_year = datetime.now().year - years
    
    for year_offset in range(years):
        year = start_year + year_offset
        warming = warming_rate * year_offset
        
        for month in range(12):
            date = datetime(year, month + 1, 15)
            temp = base_annual_sst + seasonal[month] + warming + np.random.normal(0, 0.35)
            data.append({'date': date, 'sst': round(temp, 2), 'year': year, 'month': month + 1})
    
    return pd.DataFrame(data)


def get_historical_cuti(site, years=20):
    """Generate historical CUTI data."""
    lat = site['lat']
    region = site['region']
    params = REGIONAL_PARAMS.get(region, REGIONAL_PARAMS["South Central"])
    upwell_mult = UPWELLING_MULTIPLIER.get(site.get('upwelling_zone', 'moderate'), 1.0)
    
    np.random.seed(int(abs(lat * 1000 + 1)) % 100000)
    
    base_cuti = 0.6 * params['upwelling_strength'] * upwell_mult
    pattern = _get_seasonal_cuti_pattern()
    
    data = []
    start_year = datetime.now().year - years
    
    for year_offset in range(years):
        year = start_year + year_offset
        # Slight decadal variability
        decadal_var = 0.05 * np.sin(year_offset / 5)
        
        for month in range(12):
            date = datetime(year, month + 1, 15)
            cuti = (base_cuti + decadal_var) * pattern[month] + np.random.normal(0, 0.06)
            data.append({'date': date, 'cuti': round(max(0, cuti), 3), 'year': year, 'month': month + 1})
    
    return pd.DataFrame(data)


def get_planting_risk_calendar(site, planting_month):
    """Generate 12-month risk calendar starting from planting month."""
    monthly_sst = site['monthly_sst']
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    
    calendar = []
    for i in range(12):
        month_idx = (planting_month - 1 + i) % 12
        temp = monthly_sst[month_idx]
        
        if temp >= 18:
            risk = "High"
        elif temp >= 17:
            risk = "Moderate"
        elif temp < 11:
            risk = "Cold"
        else:
            risk = "Optimal"
        
        calendar.append({
            'month_number': i + 1,
            'month_name': months[month_idx],
            'sst': temp,
            'risk_level': risk,
        })
    
    return pd.DataFrame(calendar)


def get_suitability_rating(score):
    """Convert numeric score to rating."""
    if score >= 80:
        return "Excellent"
    elif score >= 65:
        return "Good"
    elif score >= 50:
        return "Moderate"
    elif score >= 35:
        return "Marginal"
    else:
        return "Poor"


def get_confidence_level(site):
    """Assess confidence level for site recommendation."""
    score = site['suitability_score']
    stability = site['thermal_stability']
    years_viable = site['years_until_marginal']
    kelp = site['kelp_presence']
    
    if score >= 75 and stability >= 65 and years_viable >= 20 and kelp >= 0.7:
        return "High", "Excellent candidate with cool, stable waters and strong historical kelp presence. Long-term viability is strong."
    elif score >= 60 and years_viable >= 10:
        return "Medium", "Viable site with good conditions. Some monitoring recommended as temperatures approach thresholds."
    else:
        return "Low", "Site has significant challenges including thermal stress risk. Consider alternatives or intensive monitoring."


def get_sites_by_region(region):
    """Get all sites in a specific region."""
    all_sites = get_all_sites()
    return all_sites[all_sites['region'] == region]


def get_top_sites(n=5):
    """Get the top N sites by suitability score."""
    all_sites = get_all_sites()
    return all_sites.head(n)


if __name__ == "__main__":
    print("=== KelpCast Site Data ===\n")
    
    sites = get_all_sites()
    
    print(f"Total sites: {len(sites)}\n")
    print("Top 10 Sites by Suitability:\n")
    cols = ['rank', 'name', 'region', 'suitability_score', 'summer_mean_sst', 'thermal_stability', 'years_until_marginal']
    print(sites[cols].head(10).to_string(index=False))
    
    print("\n\nBy Region:\n")
    region_summary = sites.groupby('region').agg({
        'suitability_score': 'mean',
        'summer_mean_sst': 'mean',
        'years_until_marginal': 'mean'
    }).round(1).sort_values('suitability_score', ascending=False)
    print(region_summary)
