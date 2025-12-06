import traceback
import os

def main():
    print("Starting evaluate_model.py")
    base = os.getcwd()
    print(f"Working dir: {base}")

    # Check expected files
    model_path = os.path.join(base, 'license_plate_detector.pt')
    yaml_candidate_1 = os.path.join(base, 'dataset', 'data.yaml')
    yaml_candidate_2 = os.path.join(base, 'datasets', 'data.yaml')
    print('Checking paths:')
    print(' - license_plate_detector.pt exists ->', os.path.exists(model_path))
    print(' - dataset/data.yaml exists ->', os.path.exists(yaml_candidate_1))
    print(' - datasets/data.yaml exists ->', os.path.exists(yaml_candidate_2))

    # Choose the correct data yaml if present
    if os.path.exists(yaml_candidate_2):
        data_yaml = yaml_candidate_2
    else:
        data_yaml = yaml_candidate_1

    try:
        print('\nLoading model...')
        # Importing ultralytics can trigger heavy imports; do it here so earlier diagnostics always print
        from ultralytics import YOLO
        model = YOLO(model_path)
        print('Model loaded successfully')

        print(f"Running validation with data='{data_yaml}' (split='val')")
        results = model.val(data=data_yaml, split='val')

        # Print main results
        print("\n--- Evaluation Metrics ---")
        try:
            print(f"mAP50-95: {results.box.map:.4f}")
            print(f"mAP50: {results.box.map50:.4f}")
            print(f"mAP75: {results.box.map75:.4f}")

            # Print per-class results
            print("\nPer-class mAPs:")
            for i, m in enumerate(results.box.maps):
                print(f"Class {i}: {m:.4f}")

            # Print precision and recall
            print(f"\nPrecision: {results.box.p:.4f}")
            print(f"Recall: {results.box.r:.4f}")
        except Exception:
            print('Could not read metrics from results object; dumping repr:')
            print(repr(results))

        print("\nEvaluation Complete! Check 'runs/val/' for confusion matrix and plots.")

    except Exception as e:
        print('\nAn exception occurred during evaluation:')
        print(str(e))
        traceback.print_exc()

if __name__ == '__main__':
    main()
