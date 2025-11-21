"""
Crop Monitoring and NDVI Analysis Module
Analyzes crop health using image processing and NDVI calculations
"""

import numpy as np
from typing import Tuple, List, Dict, Optional
from dataclasses import dataclass
from enum import Enum
import json
import time
import random


class HealthStatus(Enum):
    """Crop health status classification"""
    EXCELLENT = "excellent"
    GOOD = "good"
    MODERATE = "moderate"
    POOR = "poor"
    CRITICAL = "critical"


@dataclass
class CropAnalysisResult:
    """Result of crop analysis"""
    ndvi_mean: float
    ndvi_min: float
    ndvi_max: float
    health_status: HealthStatus
    health_percentage: float
    stress_areas: List[Dict]
    recommendations: List[str]
    timestamp: float

    def to_dict(self) -> dict:
        return {
            'ndvi_mean': round(self.ndvi_mean, 3),
            'ndvi_min': round(self.ndvi_min, 3),
            'ndvi_max': round(self.ndvi_max, 3),
            'health_status': self.health_status.value,
            'health_percentage': round(self.health_percentage, 1),
            'stress_areas': self.stress_areas,
            'recommendations': self.recommendations,
            'timestamp': self.timestamp
        }


class NDVICalculator:
    """
    NDVI (Normalized Difference Vegetation Index) Calculator
    NDVI = (NIR - RED) / (NIR + RED)

    NDVI ranges:
    - -1.0 to 0.0: Water, bare soil, rocks, clouds
    - 0.0 to 0.2: Bare soil, dead plants
    - 0.2 to 0.4: Sparse vegetation, stressed plants
    - 0.4 to 0.6: Moderate vegetation
    - 0.6 to 0.8: Dense healthy vegetation
    - 0.8 to 1.0: Very dense healthy vegetation
    """

    @staticmethod
    def calculate_ndvi(nir: np.ndarray, red: np.ndarray) -> np.ndarray:
        """
        Calculate NDVI from NIR and RED band arrays

        Args:
            nir: Near-infrared band array
            red: Red band array

        Returns:
            NDVI array with values from -1 to 1
        """
        # Avoid division by zero
        denominator = nir.astype(float) + red.astype(float)
        denominator[denominator == 0] = 1e-10

        ndvi = (nir.astype(float) - red.astype(float)) / denominator
        return np.clip(ndvi, -1, 1)

    @staticmethod
    def classify_health(ndvi_value: float) -> HealthStatus:
        """Classify health status based on NDVI value"""
        if ndvi_value >= 0.6:
            return HealthStatus.EXCELLENT
        elif ndvi_value >= 0.4:
            return HealthStatus.GOOD
        elif ndvi_value >= 0.3:
            return HealthStatus.MODERATE
        elif ndvi_value >= 0.2:
            return HealthStatus.POOR
        else:
            return HealthStatus.CRITICAL

    @staticmethod
    def ndvi_to_color(ndvi: np.ndarray) -> np.ndarray:
        """
        Convert NDVI array to RGB color map
        Returns an RGB array for visualization
        """
        # Create color map
        height, width = ndvi.shape
        rgb = np.zeros((height, width, 3), dtype=np.uint8)

        # Color mapping
        # Red for low NDVI (stressed/dead vegetation)
        # Yellow for moderate NDVI
        # Green for healthy vegetation

        # Normalize NDVI to 0-1 range for color mapping
        ndvi_norm = (ndvi + 1) / 2  # Convert from [-1,1] to [0,1]

        # Red channel: high for low NDVI, low for high NDVI
        rgb[:, :, 0] = np.clip((1 - ndvi_norm) * 255, 0, 255).astype(np.uint8)

        # Green channel: high for high NDVI
        rgb[:, :, 1] = np.clip(ndvi_norm * 255, 0, 255).astype(np.uint8)

        # Blue channel: low overall
        rgb[:, :, 2] = np.clip((1 - abs(ndvi_norm - 0.5) * 2) * 100, 0, 255).astype(np.uint8)

        return rgb


class CropMonitor:
    """
    Crop Monitoring System
    Analyzes aerial imagery to assess crop health
    """

    def __init__(self):
        self.ndvi_calculator = NDVICalculator()
        self.analysis_history: List[CropAnalysisResult] = []
        self.field_zones: Dict[str, List[CropAnalysisResult]] = {}

    def simulate_multispectral_image(self,
                                      width: int = 640,
                                      height: int = 480,
                                      health_pattern: str = "mixed") -> Tuple[np.ndarray, np.ndarray]:
        """
        Simulate multispectral drone imagery for demo purposes
        Returns (NIR_band, RED_band) arrays

        Args:
            width: Image width
            height: Image height
            health_pattern: "healthy", "stressed", "mixed", "diseased"
        """
        # Create base patterns
        x = np.linspace(0, 4 * np.pi, width)
        y = np.linspace(0, 4 * np.pi, height)
        X, Y = np.meshgrid(x, y)

        # Add some random noise for realism
        noise = np.random.normal(0, 10, (height, width))

        if health_pattern == "healthy":
            # High NIR, low RED for healthy plants
            nir = 180 + 50 * np.sin(X/3) * np.cos(Y/3) + noise
            red = 50 + 20 * np.sin(X/2) * np.cos(Y/2) + noise * 0.5
        elif health_pattern == "stressed":
            # Lower NIR, higher RED for stressed plants
            nir = 100 + 30 * np.sin(X/3) * np.cos(Y/3) + noise
            red = 100 + 40 * np.sin(X/2) * np.cos(Y/2) + noise * 0.5
        elif health_pattern == "diseased":
            # Very low NIR, high RED
            nir = 70 + 20 * np.sin(X/3) * np.cos(Y/3) + noise
            red = 140 + 30 * np.sin(X/2) * np.cos(Y/2) + noise * 0.5
        else:  # mixed
            # Create zones of different health
            zone_mask = np.zeros((height, width))
            zone_mask[height//4:3*height//4, width//4:3*width//4] = 1

            nir_healthy = 180 + 40 * np.sin(X/3) * np.cos(Y/3)
            nir_stressed = 100 + 25 * np.sin(X/3) * np.cos(Y/3)

            red_healthy = 50 + 15 * np.sin(X/2) * np.cos(Y/2)
            red_stressed = 100 + 35 * np.sin(X/2) * np.cos(Y/2)

            nir = nir_healthy * zone_mask + nir_stressed * (1 - zone_mask) + noise
            red = red_healthy * zone_mask + red_stressed * (1 - zone_mask) + noise * 0.5

        # Clip to valid range
        nir = np.clip(nir, 0, 255).astype(np.uint8)
        red = np.clip(red, 0, 255).astype(np.uint8)

        return nir, red

    def analyze_image(self,
                      nir_band: np.ndarray,
                      red_band: np.ndarray,
                      zone_id: str = "default") -> CropAnalysisResult:
        """
        Analyze crop health from multispectral image bands

        Args:
            nir_band: Near-infrared band array
            red_band: Red band array
            zone_id: Identifier for the field zone

        Returns:
            CropAnalysisResult with analysis data
        """
        # Calculate NDVI
        ndvi = self.ndvi_calculator.calculate_ndvi(nir_band, red_band)

        # Calculate statistics
        ndvi_mean = float(np.mean(ndvi))
        ndvi_min = float(np.min(ndvi))
        ndvi_max = float(np.max(ndvi))

        # Determine overall health status
        health_status = self.ndvi_calculator.classify_health(ndvi_mean)

        # Calculate health percentage (percentage of healthy vegetation)
        healthy_pixels = np.sum(ndvi >= 0.4)
        total_pixels = ndvi.size
        health_percentage = (healthy_pixels / total_pixels) * 100

        # Identify stress areas (regions with low NDVI)
        stress_areas = self._identify_stress_areas(ndvi)

        # Generate recommendations
        recommendations = self._generate_recommendations(ndvi_mean, health_status, stress_areas)

        result = CropAnalysisResult(
            ndvi_mean=ndvi_mean,
            ndvi_min=ndvi_min,
            ndvi_max=ndvi_max,
            health_status=health_status,
            health_percentage=health_percentage,
            stress_areas=stress_areas,
            recommendations=recommendations,
            timestamp=time.time()
        )

        # Store in history
        self.analysis_history.append(result)
        if zone_id not in self.field_zones:
            self.field_zones[zone_id] = []
        self.field_zones[zone_id].append(result)

        return result

    def _identify_stress_areas(self, ndvi: np.ndarray) -> List[Dict]:
        """Identify areas of crop stress"""
        stress_areas = []
        height, width = ndvi.shape

        # Grid-based analysis
        grid_size = 5
        cell_height = height // grid_size
        cell_width = width // grid_size

        for i in range(grid_size):
            for j in range(grid_size):
                cell = ndvi[i*cell_height:(i+1)*cell_height,
                           j*cell_width:(j+1)*cell_width]
                cell_mean = float(np.mean(cell))

                if cell_mean < 0.3:
                    stress_level = "high" if cell_mean < 0.2 else "moderate"
                    stress_areas.append({
                        'grid_position': (i, j),
                        'ndvi_mean': round(cell_mean, 3),
                        'stress_level': stress_level,
                        'relative_position': f"Row {i+1}, Col {j+1}"
                    })

        return stress_areas

    def _generate_recommendations(self,
                                   ndvi_mean: float,
                                   health_status: HealthStatus,
                                   stress_areas: List[Dict]) -> List[str]:
        """Generate actionable recommendations based on analysis"""
        recommendations = []

        if health_status == HealthStatus.EXCELLENT:
            recommendations.append("Crops are in excellent condition. Continue current management practices.")
            recommendations.append("Consider optimizing irrigation to maintain water efficiency.")
        elif health_status == HealthStatus.GOOD:
            recommendations.append("Overall crop health is good.")
            recommendations.append("Monitor growth patterns weekly for early detection of issues.")
        elif health_status == HealthStatus.MODERATE:
            recommendations.append("Some areas show signs of stress. Investigate root causes.")
            recommendations.append("Check soil moisture levels and nutrient availability.")
            recommendations.append("Consider targeted fertilizer application in stressed zones.")
        elif health_status == HealthStatus.POOR:
            recommendations.append("ALERT: Significant crop stress detected.")
            recommendations.append("Immediate inspection of affected areas recommended.")
            recommendations.append("Test soil pH and nutrient levels.")
            recommendations.append("Check for pest infestation or disease symptoms.")
        else:  # CRITICAL
            recommendations.append("CRITICAL: Severe crop damage detected!")
            recommendations.append("Urgent ground-level inspection required.")
            recommendations.append("Consider soil and plant tissue sampling for laboratory analysis.")
            recommendations.append("Consult with agricultural specialist immediately.")

        # Add recommendations based on stress areas
        high_stress_count = sum(1 for area in stress_areas if area['stress_level'] == 'high')
        if high_stress_count > 0:
            recommendations.append(f"Focus attention on {high_stress_count} high-stress areas identified in the field.")

        return recommendations

    def get_trend_analysis(self, zone_id: str = None) -> Dict:
        """Analyze trends over multiple surveys"""
        if zone_id and zone_id in self.field_zones:
            history = self.field_zones[zone_id]
        else:
            history = self.analysis_history

        if len(history) < 2:
            return {
                'trend': 'insufficient_data',
                'message': 'Need at least 2 surveys for trend analysis'
            }

        ndvi_values = [r.ndvi_mean for r in history]
        health_values = [r.health_percentage for r in history]

        # Calculate trends
        ndvi_trend = ndvi_values[-1] - ndvi_values[0]
        health_trend = health_values[-1] - health_values[0]

        trend_direction = 'improving' if ndvi_trend > 0.05 else ('declining' if ndvi_trend < -0.05 else 'stable')

        return {
            'trend': trend_direction,
            'ndvi_change': round(ndvi_trend, 3),
            'health_change': round(health_trend, 1),
            'surveys_analyzed': len(history),
            'first_survey': history[0].timestamp,
            'latest_survey': history[-1].timestamp
        }

    def generate_field_report(self) -> Dict:
        """Generate comprehensive field report"""
        if not self.analysis_history:
            return {'error': 'No analysis data available'}

        latest = self.analysis_history[-1]
        trend = self.get_trend_analysis()

        report = {
            'report_generated': time.time(),
            'total_surveys': len(self.analysis_history),
            'latest_analysis': latest.to_dict(),
            'trend_analysis': trend,
            'zones_monitored': list(self.field_zones.keys()),
            'summary': self._generate_summary(latest, trend)
        }

        return report

    def _generate_summary(self, latest: CropAnalysisResult, trend: Dict) -> str:
        """Generate human-readable summary"""
        summary_parts = [
            f"Field Health Report",
            f"==================",
            f"Overall Health Status: {latest.health_status.value.upper()}",
            f"NDVI Index: {latest.ndvi_mean:.3f}",
            f"Healthy Vegetation: {latest.health_percentage:.1f}%",
            f"",
            f"Trend: {trend.get('trend', 'N/A').upper()}"
        ]

        if latest.stress_areas:
            summary_parts.append(f"Stress Areas Identified: {len(latest.stress_areas)}")

        summary_parts.append("")
        summary_parts.append("Recommendations:")
        for i, rec in enumerate(latest.recommendations[:3], 1):
            summary_parts.append(f"  {i}. {rec}")

        return "\n".join(summary_parts)


class CropTypeClassifier:
    """
    Simple crop type classification based on spectral signatures
    """

    CROP_SIGNATURES = {
        'wheat': {'ndvi_range': (0.3, 0.7), 'typical_color': 'golden-green'},
        'rice': {'ndvi_range': (0.4, 0.8), 'typical_color': 'bright-green'},
        'corn': {'ndvi_range': (0.5, 0.9), 'typical_color': 'dark-green'},
        'soybean': {'ndvi_range': (0.4, 0.75), 'typical_color': 'medium-green'},
        'cotton': {'ndvi_range': (0.3, 0.6), 'typical_color': 'light-green'},
    }

    @classmethod
    def classify(cls, ndvi_mean: float) -> List[Dict]:
        """
        Suggest possible crop types based on NDVI signature
        Returns list of possible crops with confidence scores
        """
        matches = []

        for crop, signature in cls.CROP_SIGNATURES.items():
            min_ndvi, max_ndvi = signature['ndvi_range']
            if min_ndvi <= ndvi_mean <= max_ndvi:
                # Calculate confidence based on how close to center of range
                center = (min_ndvi + max_ndvi) / 2
                distance = abs(ndvi_mean - center)
                range_half = (max_ndvi - min_ndvi) / 2
                confidence = (1 - distance / range_half) * 100

                matches.append({
                    'crop': crop,
                    'confidence': round(confidence, 1),
                    'typical_color': signature['typical_color']
                })

        # Sort by confidence
        matches.sort(key=lambda x: x['confidence'], reverse=True)
        return matches


# Demo function
def run_demo():
    """Run crop monitoring demonstration"""
    print("=" * 60)
    print("CROP MONITORING & NDVI ANALYSIS DEMO")
    print("=" * 60)

    monitor = CropMonitor()

    # Simulate surveys with different patterns
    patterns = ["healthy", "mixed", "stressed"]

    for i, pattern in enumerate(patterns):
        print(f"\n--- Survey {i+1}: {pattern.upper()} field pattern ---")

        # Generate simulated multispectral image
        nir, red = monitor.simulate_multispectral_image(
            width=640,
            height=480,
            health_pattern=pattern
        )

        # Analyze the image
        result = monitor.analyze_image(nir, red, zone_id=f"zone_{i+1}")

        print(f"NDVI Mean: {result.ndvi_mean:.3f}")
        print(f"Health Status: {result.health_status.value}")
        print(f"Health Percentage: {result.health_percentage:.1f}%")
        print(f"Stress Areas Found: {len(result.stress_areas)}")
        print("\nRecommendations:")
        for rec in result.recommendations[:2]:
            print(f"  - {rec}")

    # Generate final report
    print("\n" + "=" * 60)
    print("COMPREHENSIVE FIELD REPORT")
    print("=" * 60)

    report = monitor.generate_field_report()
    print(report['summary'])


if __name__ == "__main__":
    run_demo()
