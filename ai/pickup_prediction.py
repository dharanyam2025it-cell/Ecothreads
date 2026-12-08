from datetime import datetime, timedelta

class AIPickupPredictor:
    @staticmethod
    def generate_regional_predictions(db):
        """
        Analyzes historical waste submissions, pending pickup density, weight, and location patterns.
        Returns data-driven pickup priority levels (HIGH, MEDIUM, LOW) and AI operational advice per region.
        """
        submissions = list(db.waste_submissions.find({}))
        
        # Region aggregation dictionary
        regions = {
            'Tiruppur': {'total_kg': 0.0, 'pending_count': 0, 'total_count': 0, 'completed_count': 0},
            'Coimbatore': {'total_kg': 0.0, 'pending_count': 0, 'total_count': 0, 'completed_count': 0},
            'Erode': {'total_kg': 0.0, 'pending_count': 0, 'total_count': 0, 'completed_count': 0},
            'Salem': {'total_kg': 0.0, 'pending_count': 0, 'total_count': 0, 'completed_count': 0},
            'Chennai': {'total_kg': 0.0, 'pending_count': 0, 'total_count': 0, 'completed_count': 0},
            'Madurai': {'total_kg': 0.0, 'pending_count': 0, 'total_count': 0, 'completed_count': 0},
            'Karur': {'total_kg': 0.0, 'pending_count': 0, 'total_count': 0, 'completed_count': 0},
        }

        for sub in submissions:
            loc = sub.get('location', 'Tiruppur')
            # Find matching region key
            matched_region = 'Tiruppur'
            for r in regions.keys():
                if r.lower() in loc.lower():
                    matched_region = r
                    break
            
            w_kg = float(sub.get('weight', 0))
            status = sub.get('status', 'Submitted')

            regions[matched_region]['total_kg'] += w_kg
            regions[matched_region]['total_count'] += 1
            if status in ['Submitted', 'Recycler Matched', 'Pickup Accepted', 'Pending']:
                regions[matched_region]['pending_count'] += 1
            elif status in ['Collected', 'Processed']:
                regions[matched_region]['completed_count'] += 1

        results = []
        for region, stats in regions.items():
            kg = stats['total_kg']
            pending = stats['pending_count']
            total = stats['total_count']

            # Priority Score Calculation formula
            # Score = (pending * 25) + (kg * 1.5) + (total * 5)
            score = (pending * 25) + (kg * 1.5) + (total * 5)

            if score >= 60 or pending >= 3:
                priority = 'HIGH'
                badge_class = 'bg-danger'
                action_text = f"Prioritize pickup dispatch in {region} due to high pending requests ({pending}) and total volume ({kg:.1f} kg)."
            elif score >= 25 or pending >= 1:
                priority = 'MEDIUM'
                badge_class = 'bg-warning text-dark'
                action_text = f"Moderate collection demand in {region}. Plan scheduled logistics routes within 48 hours."
            else:
                priority = 'LOW'
                badge_class = 'bg-info text-dark'
                action_text = f"Low pickup volume in {region}. Regular weekly collection schedule is sufficient."

            results.append({
                'region': region,
                'priority': priority,
                'priority_score': round(score, 1),
                'badge_class': badge_class,
                'total_kg': round(kg, 1),
                'pending_requests': pending,
                'total_submissions': total,
                'recommendation': action_text
            })

        # Sort by priority score descending
        results.sort(key=lambda x: x['priority_score'], reverse=True)
        return results
