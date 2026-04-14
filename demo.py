#!/usr/bin/env python3
"""
Adaptive IDS - Demonstration and Testing Script

This script demonstrates all features of the Adaptive IDS system:
- Training the model
- Making predictions
- Submit feedback
- Model improvement
- Batch processing
"""

import sys
import json
import time
from datetime import datetime

try:
    import requests
    import pandas as pd
    import numpy as np
except ImportError:
    print("Installing required packages...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests", "pandas", "numpy"])
    import requests
    import pandas as pd
    import numpy as np

from data_generator import build_live_event, ATTACK_PROFILES
from model import AdaptiveIDS

# Configuration
API_BASE_URL = "http://localhost:5000"
FEATURE_COLUMNS = [
    "duration", "src_bytes", "dst_bytes", "wrong_fragment", "urgent",
    "hot", "num_failed_logins", "count", "srv_count",
    "same_srv_rate", "diff_srv_rate", "dst_host_count", "dst_host_srv_count"
]


def print_header(text):
    """Print formatted header"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")


def print_success(text):
    """Print success message"""
    print(f"✅ {text}")


def print_error(text):
    """Print error message"""
    print(f"❌ {text}")


def print_info(text):
    """Print info message"""
    print(f"ℹ️  {text}")


def test_api_connection():
    """Test connection to API"""
    print_header("1️⃣  API Connection Test")
    
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print_success("API is reachable!")
            print(f"   Status: {data.get('status')}")
            print(f"   Model trained: {data.get('model_trained')}")
            print(f"   Model updates: {data.get('model_updates')}")
            return True
        else:
            print_error(f"API returned status code {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Failed to connect to API: {str(e)}")
        print_info("Make sure to run: python api_server.py")
        return False


def demo_single_prediction():
    """Demonstrate single event prediction"""
    print_header("2️⃣  Single Event Prediction")
    
    # Create a normal event
    event = build_live_event(None, random_seed=42)
    event_dict = event[FEATURE_COLUMNS].iloc[0].to_dict()
    
    print("🔹 Testing NORMAL event prediction:")
    print(f"   Event: {json.dumps({k: round(v, 2) for k, v in event_dict.items()}, indent=6)}")
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/predict",
            json=event_dict,
            timeout=5
        )
        
        if response.status_code == 200:
            result = response.json()
            print_success("Prediction received!")
            print(f"   Predicted Attack: {result['predicted_attack']}")
            print(f"   Confidence: {result['confidence']:.2f}")
            print(f"   Anomaly Score: {result['anomaly_score']:.2f}")
            print(f"   Security Status: {result['security_status']}")
            print(f"   Suggested Action: {result['suggested_action']}")
            print(f"   Explanation: {result['explanation']}")
            return True
        else:
            print_error(f"Prediction failed: {response.text}")
            return False
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False


def demo_attack_detection():
    """Demonstrate attack detection"""
    print_header("3️⃣  Attack Detection Demo")
    
    attack_types = ["dos", "probe", "r2l"]
    
    for attack_type in attack_types:
        print(f"\n🔹 Testing {attack_type.upper()} attack:")
        
        # Create attack event
        event = build_live_event(None)
        event["attack_type"] = attack_type
        
        # Amplify attack features
        if attack_type == "dos":
            event["count"] = event["count"] * 5
            event["srv_count"] = event["srv_count"] * 4
            event["src_bytes"] = event["src_bytes"] * 0.1
        elif attack_type == "probe":
            event["diff_srv_rate"] = 0.8
            event["count"] = event["count"] * 2
        elif attack_type == "r2l":
            event["num_failed_logins"] = 10
            event["src_bytes"] = event["src_bytes"] * 0.1
        
        event_dict = event[FEATURE_COLUMNS].iloc[0].to_dict()
        
        try:
            response = requests.post(
                f"{API_BASE_URL}/api/predict",
                json=event_dict,
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                print_success(f"Detected as: {result['predicted_attack']}")
                print(f"   Status: {result['security_status']}")
                print(f"   Confidence: {result['confidence']:.2f}")
                if result['security_status'] != "NORMAL":
                    print(f"   🚨 Security Status: {result['security_status']}")
            else:
                print_error(f"Prediction failed: {response.text}")
        except Exception as e:
            print_error(f"Request failed: {str(e)}")
        
        time.sleep(0.5)


def demo_batch_processing():
    """Demonstrate batch prediction"""
    print_header("4️⃣  Batch Processing Demo")
    
    print("🔹 Generating 10 events for batch processing...")
    
    events = [build_live_event(None)[FEATURE_COLUMNS].iloc[0].to_dict() 
              for _ in range(10)]
    
    payload = {"events": events}
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/batch-predict",
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print_success(f"Processed {result['total_events']} events!")
            
            # Count by status
            normal_count = sum(1 for p in result['predictions'] 
                             if p['security_status'] == 'NORMAL')
            suspicious_count = sum(1 for p in result['predictions'] 
                                 if p['security_status'] == 'SUSPICIOUS')
            critical_count = sum(1 for p in result['predictions'] 
                               if p['security_status'] == 'CRITICAL ATTACK')
            
            print(f"\n   Results Summary:")
            print(f"   ✅ Normal: {normal_count}")
            print(f"   ⚠️  Suspicious: {suspicious_count}")
            print(f"   🚨 Critical: {critical_count}")
            
            # Show sample predictions
            print(f"\n   Sample Predictions:")
            for idx, pred in enumerate(result['predictions'][:3]):
                print(f"   Event {idx+1}: {pred['predicted_attack']} ({pred['security_status']})")
            
            return True
        else:
            print_error(f"Batch processing failed: {response.text}")
            return False
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False


def demo_model_info():
    """Display model information"""
    print_header("5️⃣  Model Information")
    
    try:
        response = requests.get(f"{API_BASE_URL}/api/model-info", timeout=5)
        
        if response.status_code == 200:
            info = response.json()
            print_success("Model Information Retrieved!")
            print(f"   Trained: {info['is_trained']}")
            print(f"   Total Updates: {info['update_count']}")
            print(f"   Total Features: {info['total_features']}")
            print(f"\n   Feature List:")
            for i, feat in enumerate(info['feature_names'], 1):
                print(f"   {i:2d}. {feat}")
            return True
        else:
            print_error(f"Failed to get model info: {response.text}")
            return False
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False


def demo_feature_importance():
    """Show feature importance"""
    print_header("6️⃣  Feature Importance")
    
    try:
        response = requests.get(f"{API_BASE_URL}/api/explain/6", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print_success("Top 6 Important Features:")
            print()
            
            for idx, feat in enumerate(data['top_features'], 1):
                bar_length = int(feat['importance'] * 100)
                bar = "█" * bar_length
                print(f"   {idx}. {feat['name']:20s} │{bar}")
            
            return True
        else:
            print_error(f"Failed to get features: {response.text}")
            return False
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False


def demo_feedback_learning():
    """Demonstrate user feedback and retraining"""
    print_header("7️⃣  Adaptive Learning with User Feedback")
    
    # Create an event that might be misclassified
    event = build_live_event(None)
    event_dict = event[FEATURE_COLUMNS].iloc[0].to_dict()
    
    # First prediction
    print("🔹 Step 1: Initial prediction")
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/predict",
            json=event_dict,
            timeout=5
        )
        
        if response.status_code != 200:
            print_error("Prediction failed")
            return False
        
        initial_pred = response.json()
        print(f"   Initial prediction: {initial_pred['predicted_attack']}")
        print(f"   Confidence: {initial_pred['confidence']:.2f}")
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False
    
    # Submit feedback
    print("\n🔹 Step 2: Submit corrected label (feedback)")
    correct_label = "probe"  # Assume we correct it to probe
    
    feedback_payload = {
        "event": event_dict,
        "correct_label": correct_label
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/feedback",
            json=feedback_payload,
            timeout=5
        )
        
        if response.status_code == 200:
            feedback_result = response.json()
            print_success(f"Feedback submitted! Label: {correct_label}")
            print(f"   Model updates: {feedback_result['model_updates']}")
        else:
            print_error(f"Feedback failed: {response.text}")
            return False
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False
    
    # Make new prediction after feedback
    print("\n🔹 Step 3: Make prediction after retraining")
    time.sleep(1)  # Give model time to update
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/predict",
            json=event_dict,
            timeout=5
        )
        
        if response.status_code == 200:
            new_pred = response.json()
            print_success("New prediction generated!")
            print(f"   Updated prediction: {new_pred['predicted_attack']}")
            print(f"   Confidence: {new_pred['confidence']:.2f}")
            
            if new_pred['predicted_attack'] != initial_pred['predicted_attack']:
                print("\n   ✅ Model adapted to feedback!")
            else:
                print("\n   ℹ️  Model maintaining previous assessment")
        else:
            print_error("Prediction failed")
            return False
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False
    
    return True


def demo_local_model():
    """Demonstrate local model usage (without API)"""
    print_header("8️⃣  Local Model Demo (No API Required)")
    
    print("🔹 Training local model...")
    
    try:
        from data_generator import build_synthetic_dataset
        
        dataset = build_synthetic_dataset(sample_count=300)
        ids = AdaptiveIDS()
        ids.fit(dataset, feature_names=FEATURE_COLUMNS)
        
        print_success("Model trained locally!")
        
        # Make predictions
        print("\n🔹 Making local predictions...")
        
        events = [build_live_event(None) for _ in range(5)]
        test_df = pd.concat(events, ignore_index=True)
        
        results = ids.predict(test_df[FEATURE_COLUMNS], return_explanations=True)
        
        print_success(f"Generated {len(results)} predictions!")
        
        for idx, row in results.head(3).iterrows():
            print(f"\n   Event {idx+1}:")
            print(f"   - Attack: {row['predicted_attack']}")
            print(f"   - Status: {row['security_status']}")
            print(f"   - Confidence: {row['confidence']:.2f}")
            print(f"   - Explanation: {row['explanation'][:60]}...")
        
        return True
    except Exception as e:
        print_error(f"Local model demo failed: {str(e)}")
        return False


def main():
    """Run all demonstrations"""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 68 + "║")
    print("║" + "  🛡️  ADAPTIVE INTRUSION DETECTION SYSTEM - DEMO  ".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "=" * 68 + "╝")
    
    print(f"\n⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 API URL: {API_BASE_URL}\n")
    
    results = {}
    
    # Test API connection
    if test_api_connection():
        results['connection'] = True
        
        # Run API demos
        results['single_prediction'] = demo_single_prediction()
        results['attack_detection'] = demo_attack_detection()
        results['batch_processing'] = demo_batch_processing()
        results['model_info'] = demo_model_info()
        results['feature_importance'] = demo_feature_importance()
        results['feedback_learning'] = demo_feedback_learning()
    else:
        results['connection'] = False
        print_info("Skipping API tests. Running local model demo instead...")
    
    # Always run local model demo
    results['local_model'] = demo_local_model()
    
    # Summary
    print_header("📊 Demo Summary")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    print(f"Tests passed: {passed}/{total}\n")
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status} - {test_name.replace('_', ' ').title()}")
    
    print(f"\n⏰ Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n" + "="*70)
    print("🎉 Demo completed! Check out the dashboard: http://localhost:8501")
    print("="*70 + "\n")
    
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
