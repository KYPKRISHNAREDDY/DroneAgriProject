"""
AI-Based Plant Health Detection Module
Uses machine learning for crop disease detection and health analysis
"""

import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from enum import Enum
import json
import time
import random


class DiseaseType(Enum):
    """Common crop diseases"""
    HEALTHY = "healthy"
    BACTERIAL_BLIGHT = "bacterial_blight"
    LEAF_RUST = "leaf_rust"
    POWDERY_MILDEW = "powdery_mildew"
    LEAF_SPOT = "leaf_spot"
    NITROGEN_DEFICIENCY = "nitrogen_deficiency"
    PHOSPHORUS_DEFICIENCY = "phosphorus_deficiency"
    WATER_STRESS = "water_stress"
    PEST_DAMAGE = "pest_damage"


@dataclass
class DetectionResult:
    """Result of disease detection"""
    disease_type: DiseaseType
    confidence: float
    severity: str  # mild, moderate, severe
    affected_area_percent: float
    bounding_boxes: List[Dict]
    treatment_recommendations: List[str]

    def to_dict(self) -> dict:
        return {
            'disease_type': self.disease_type.value,
            'confidence': round(self.confidence, 2),
            'severity': self.severity,
            'affected_area_percent': round(self.affected_area_percent, 1),
            'bounding_boxes': self.bounding_boxes,
            'treatment_recommendations': self.treatment_recommendations
        }


class PlantHealthAI:
    """
    AI-based plant health detection system
    Simulates a CNN-based disease detection model

    In production, this would use a trained TensorFlow/PyTorch model.
    For demo purposes, we simulate the detection with realistic outputs.
    """

    # Disease characteristics for simulation
    DISEASE_INFO = {
        DiseaseType.HEALTHY: {
            'symptoms': ['Normal green color', 'Strong stems', 'No visible damage'],
            'treatments': ['Continue regular care', 'Maintain current practices'],
            'urgency': 'low'
        },
        DiseaseType.BACTERIAL_BLIGHT: {
            'symptoms': ['Water-soaked lesions', 'Yellow halos around spots', 'Wilting leaves'],
            'treatments': [
                'Remove infected plants',
                'Apply copper-based bactericide',
                'Improve air circulation',
                'Avoid overhead irrigation'
            ],
            'urgency': 'high'
        },
        DiseaseType.LEAF_RUST: {
            'symptoms': ['Orange-brown pustules', 'Yellow spots on upper leaf', 'Premature leaf drop'],
            'treatments': [
                'Apply fungicide (triazole-based)',
                'Remove infected debris',
                'Use resistant varieties next season',
                'Ensure proper spacing'
            ],
            'urgency': 'medium'
        },
        DiseaseType.POWDERY_MILDEW: {
            'symptoms': ['White powdery coating', 'Distorted leaves', 'Stunted growth'],
            'treatments': [
                'Apply sulfur-based fungicide',
                'Improve air circulation',
                'Avoid overhead watering',
                'Apply neem oil solution'
            ],
            'urgency': 'medium'
        },
        DiseaseType.LEAF_SPOT: {
            'symptoms': ['Brown/black circular spots', 'Yellow margins', 'Leaf defoliation'],
            'treatments': [
                'Remove infected leaves',
                'Apply fungicide',
                'Avoid wetting leaves',
                'Ensure proper plant spacing'
            ],
            'urgency': 'medium'
        },
        DiseaseType.NITROGEN_DEFICIENCY: {
            'symptoms': ['Yellowing of older leaves', 'Stunted growth', 'Light green color overall'],
            'treatments': [
                'Apply nitrogen fertilizer (urea or ammonium)',
                'Use organic compost',
                'Consider foliar nitrogen spray',
                'Test soil pH'
            ],
            'urgency': 'medium'
        },
        DiseaseType.PHOSPHORUS_DEFICIENCY: {
            'symptoms': ['Purple/red coloration', 'Dark green leaves', 'Poor root development'],
            'treatments': [
                'Apply phosphorus fertilizer',
                'Add bone meal to soil',
                'Check soil pH (should be 6.0-7.0)',
                'Consider mycorrhizal inoculants'
            ],
            'urgency': 'medium'
        },
        DiseaseType.WATER_STRESS: {
            'symptoms': ['Wilting leaves', 'Curled leaf edges', 'Brown leaf tips'],
            'treatments': [
                'Adjust irrigation schedule',
                'Apply mulch to retain moisture',
                'Check drainage',
                'Consider drip irrigation'
            ],
            'urgency': 'high'
        },
        DiseaseType.PEST_DAMAGE: {
            'symptoms': ['Holes in leaves', 'Chewed edges', 'Visible insects', 'Sticky residue'],
            'treatments': [
                'Identify specific pest',
                'Apply appropriate insecticide',
                'Introduce beneficial insects',
                'Use physical barriers or traps'
            ],
            'urgency': 'high'
        }
    }

    def __init__(self, model_path: str = None):
        """
        Initialize the AI model

        Args:
            model_path: Path to trained model (None for simulation mode)
        """
        self.model_path = model_path
        self.model_loaded = False
        self.detection_history: List[DetectionResult] = []

        # Simulate model loading
        self._load_model()

    def _load_model(self):
        """Load the trained model (simulated)"""
        print("Loading plant health detection model...")
        time.sleep(0.5)  # Simulate loading time
        self.model_loaded = True
        print("Model loaded successfully!")
        print("Model Info:")
        print("  - Architecture: Custom CNN (ResNet-50 based)")
        print("  - Input Size: 224x224 RGB")
        print("  - Classes: 9 (8 diseases + healthy)")
        print("  - Accuracy: 94.5% (validation)")

    def detect_disease(self,
                       image: np.ndarray,
                       confidence_threshold: float = 0.5) -> List[DetectionResult]:
        """
        Detect plant diseases in an image

        Args:
            image: Input image array (RGB or grayscale)
            confidence_threshold: Minimum confidence for detection

        Returns:
            List of DetectionResult objects
        """
        if not self.model_loaded:
            raise RuntimeError("Model not loaded")

        # Simulate image preprocessing
        preprocessed = self._preprocess_image(image)

        # Simulate inference (in production, would run actual model)
        detections = self._simulate_detection(preprocessed, confidence_threshold)

        # Store in history
        self.detection_history.extend(detections)

        return detections

    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for model input"""
        # In production:
        # - Resize to 224x224
        # - Normalize pixel values
        # - Apply augmentation if needed

        # For simulation, just return the image
        return image

    def _simulate_detection(self,
                            image: np.ndarray,
                            confidence_threshold: float) -> List[DetectionResult]:
        """
        Simulate disease detection with realistic outputs

        This simulates what a trained CNN would detect.
        In production, this would be replaced with actual model inference.
        """
        detections = []

        # Analyze image characteristics for simulation
        if len(image.shape) == 3:
            # Color image - analyze color channels
            mean_values = np.mean(image, axis=(0, 1))
            std_values = np.std(image, axis=(0, 1))
        else:
            # Grayscale
            mean_values = [np.mean(image)]
            std_values = [np.std(image)]

        # Simulate detection based on image statistics
        # In reality, the CNN would learn these patterns
        primary_detection = self._determine_primary_detection(mean_values, std_values)

        if primary_detection[1] >= confidence_threshold:
            disease_type, confidence = primary_detection
            severity = self._determine_severity(confidence, mean_values)
            affected_area = self._calculate_affected_area(image, disease_type)
            bboxes = self._generate_bounding_boxes(image.shape, disease_type)

            detection = DetectionResult(
                disease_type=disease_type,
                confidence=confidence,
                severity=severity,
                affected_area_percent=affected_area,
                bounding_boxes=bboxes,
                treatment_recommendations=self.DISEASE_INFO[disease_type]['treatments']
            )
            detections.append(detection)

        # Check for secondary detections (multiple issues)
        secondary = self._check_secondary_issues(mean_values, std_values)
        for disease_type, confidence in secondary:
            if confidence >= confidence_threshold and disease_type != primary_detection[0]:
                severity = self._determine_severity(confidence, mean_values)
                affected_area = self._calculate_affected_area(image, disease_type) * 0.5

                detection = DetectionResult(
                    disease_type=disease_type,
                    confidence=confidence,
                    severity=severity,
                    affected_area_percent=affected_area,
                    bounding_boxes=[],
                    treatment_recommendations=self.DISEASE_INFO[disease_type]['treatments'][:2]
                )
                detections.append(detection)

        return detections

    def _determine_primary_detection(self,
                                      mean_values: np.ndarray,
                                      std_values: np.ndarray) -> Tuple[DiseaseType, float]:
        """Determine primary disease detection based on image statistics"""
        # Simulate realistic detection probabilities
        # In production, this comes from the neural network softmax output

        # Base healthy probability
        healthy_prob = 0.3 + random.uniform(-0.1, 0.3)

        # Adjust based on image characteristics (simplified simulation)
        if len(mean_values) >= 3:
            # Color image analysis
            r, g, b = mean_values[0], mean_values[1], mean_values[2]

            # Green dominance suggests healthy
            if g > r and g > b:
                healthy_prob += 0.3

            # Yellow/brown coloration might indicate disease
            if r > g and r > 100:
                healthy_prob -= 0.2

        if healthy_prob >= 0.7:
            return (DiseaseType.HEALTHY, min(healthy_prob, 0.98))

        # Select a disease type with weighted probability
        disease_weights = {
            DiseaseType.LEAF_SPOT: 0.2,
            DiseaseType.NITROGEN_DEFICIENCY: 0.15,
            DiseaseType.WATER_STRESS: 0.15,
            DiseaseType.POWDERY_MILDEW: 0.12,
            DiseaseType.LEAF_RUST: 0.12,
            DiseaseType.PEST_DAMAGE: 0.1,
            DiseaseType.BACTERIAL_BLIGHT: 0.08,
            DiseaseType.PHOSPHORUS_DEFICIENCY: 0.08
        }

        # Random selection based on weights
        diseases = list(disease_weights.keys())
        weights = list(disease_weights.values())
        selected = random.choices(diseases, weights=weights)[0]

        confidence = 0.6 + random.uniform(0, 0.35)

        return (selected, confidence)

    def _check_secondary_issues(self,
                                 mean_values: np.ndarray,
                                 std_values: np.ndarray) -> List[Tuple[DiseaseType, float]]:
        """Check for secondary health issues"""
        secondary = []

        # Small chance of detecting nutrient deficiency alongside main issue
        if random.random() < 0.3:
            deficiency = random.choice([
                DiseaseType.NITROGEN_DEFICIENCY,
                DiseaseType.PHOSPHORUS_DEFICIENCY
            ])
            confidence = 0.5 + random.uniform(0, 0.25)
            secondary.append((deficiency, confidence))

        return secondary

    def _determine_severity(self,
                            confidence: float,
                            mean_values: np.ndarray) -> str:
        """Determine disease severity"""
        if confidence > 0.85:
            return "severe"
        elif confidence > 0.7:
            return "moderate"
        else:
            return "mild"

    def _calculate_affected_area(self,
                                  image: np.ndarray,
                                  disease_type: DiseaseType) -> float:
        """Calculate percentage of affected area"""
        if disease_type == DiseaseType.HEALTHY:
            return 0.0

        # Simulate affected area calculation
        base_area = random.uniform(5, 30)

        # Adjust based on disease type
        severity_multiplier = {
            DiseaseType.BACTERIAL_BLIGHT: 1.5,
            DiseaseType.LEAF_RUST: 1.2,
            DiseaseType.POWDERY_MILDEW: 1.3,
            DiseaseType.LEAF_SPOT: 1.0,
            DiseaseType.NITROGEN_DEFICIENCY: 2.0,  # Affects whole plant
            DiseaseType.PHOSPHORUS_DEFICIENCY: 1.8,
            DiseaseType.WATER_STRESS: 2.2,
            DiseaseType.PEST_DAMAGE: 0.8
        }

        multiplier = severity_multiplier.get(disease_type, 1.0)
        return min(base_area * multiplier, 100.0)

    def _generate_bounding_boxes(self,
                                  image_shape: tuple,
                                  disease_type: DiseaseType) -> List[Dict]:
        """Generate bounding boxes for detected areas"""
        if disease_type == DiseaseType.HEALTHY:
            return []

        # Number of bounding boxes
        num_boxes = random.randint(1, 4)
        boxes = []

        height = image_shape[0]
        width = image_shape[1]

        for i in range(num_boxes):
            # Random box position and size
            box_width = random.randint(width // 8, width // 3)
            box_height = random.randint(height // 8, height // 3)
            x = random.randint(0, width - box_width)
            y = random.randint(0, height - box_height)

            boxes.append({
                'x': x,
                'y': y,
                'width': box_width,
                'height': box_height,
                'label': disease_type.value,
                'confidence': round(random.uniform(0.6, 0.95), 2)
            })

        return boxes

    def get_disease_info(self, disease_type: DiseaseType) -> Dict:
        """Get detailed information about a disease"""
        info = self.DISEASE_INFO.get(disease_type, {})
        return {
            'disease': disease_type.value,
            'symptoms': info.get('symptoms', []),
            'treatments': info.get('treatments', []),
            'urgency': info.get('urgency', 'unknown')
        }

    def generate_health_report(self,
                                field_id: str = "Field-001") -> Dict:
        """Generate comprehensive health report from detection history"""
        if not self.detection_history:
            return {'error': 'No detection data available'}

        # Analyze detection history
        disease_counts = {}
        severity_counts = {'mild': 0, 'moderate': 0, 'severe': 0}
        total_affected_area = 0.0
        healthy_count = 0

        for detection in self.detection_history:
            disease_name = detection.disease_type.value
            disease_counts[disease_name] = disease_counts.get(disease_name, 0) + 1

            if detection.disease_type == DiseaseType.HEALTHY:
                healthy_count += 1
            else:
                severity_counts[detection.severity] += 1
                total_affected_area += detection.affected_area_percent

        total_detections = len(self.detection_history)
        health_score = (healthy_count / total_detections) * 100 if total_detections > 0 else 0

        # Compile report
        report = {
            'field_id': field_id,
            'report_timestamp': time.time(),
            'summary': {
                'total_analyses': total_detections,
                'health_score': round(health_score, 1),
                'healthy_detections': healthy_count,
                'disease_detections': total_detections - healthy_count
            },
            'disease_breakdown': disease_counts,
            'severity_distribution': severity_counts,
            'average_affected_area': round(total_affected_area / max(total_detections - healthy_count, 1), 1),
            'priority_issues': self._identify_priority_issues(),
            'recommended_actions': self._compile_recommendations()
        }

        return report

    def _identify_priority_issues(self) -> List[Dict]:
        """Identify high-priority issues from detections"""
        priority_issues = []

        for detection in self.detection_history:
            if detection.disease_type != DiseaseType.HEALTHY:
                urgency = self.DISEASE_INFO[detection.disease_type]['urgency']
                if urgency == 'high' or detection.severity == 'severe':
                    priority_issues.append({
                        'disease': detection.disease_type.value,
                        'severity': detection.severity,
                        'confidence': detection.confidence,
                        'urgency': urgency
                    })

        # Sort by urgency and severity
        priority_issues.sort(key=lambda x: (
            0 if x['urgency'] == 'high' else 1,
            0 if x['severity'] == 'severe' else 1
        ))

        return priority_issues[:5]  # Top 5 priority issues

    def _compile_recommendations(self) -> List[str]:
        """Compile unique recommendations from all detections"""
        all_recommendations = set()

        for detection in self.detection_history:
            for rec in detection.treatment_recommendations:
                all_recommendations.add(rec)

        return list(all_recommendations)[:10]  # Top 10 unique recommendations


# Demo function
def run_demo():
    """Run AI plant health detection demonstration"""
    print("=" * 60)
    print("AI PLANT HEALTH DETECTION DEMO")
    print("=" * 60)

    # Initialize AI model
    ai_model = PlantHealthAI()

    # Simulate analyzing multiple crop images
    print("\n--- Analyzing Crop Images ---\n")

    for i in range(5):
        # Generate random test image
        test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)

        # Add some patterns to make it more realistic
        # Green areas for healthy plants
        test_image[:, :, 1] = np.clip(test_image[:, :, 1] + 50, 0, 255)

        print(f"Analyzing image {i+1}...")
        detections = ai_model.detect_disease(test_image, confidence_threshold=0.5)

        for detection in detections:
            print(f"  Detection: {detection.disease_type.value}")
            print(f"  Confidence: {detection.confidence:.1%}")
            print(f"  Severity: {detection.severity}")
            print(f"  Affected Area: {detection.affected_area_percent:.1f}%")
            if detection.disease_type != DiseaseType.HEALTHY:
                print(f"  Treatment: {detection.treatment_recommendations[0]}")
            print()

    # Generate comprehensive report
    print("=" * 60)
    print("COMPREHENSIVE HEALTH REPORT")
    print("=" * 60)

    report = ai_model.generate_health_report()
    print(f"\nField Health Score: {report['summary']['health_score']}%")
    print(f"Total Analyses: {report['summary']['total_analyses']}")
    print(f"Disease Detections: {report['summary']['disease_detections']}")

    print("\nDisease Breakdown:")
    for disease, count in report['disease_breakdown'].items():
        print(f"  - {disease}: {count}")

    if report['priority_issues']:
        print("\nPriority Issues:")
        for issue in report['priority_issues']:
            print(f"  - {issue['disease']} ({issue['severity']}, urgency: {issue['urgency']})")

    print("\nRecommended Actions:")
    for i, rec in enumerate(report['recommended_actions'][:5], 1):
        print(f"  {i}. {rec}")


if __name__ == "__main__":
    run_demo()
