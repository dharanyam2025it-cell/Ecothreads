import math

class AIRecyclerMatcher:
    # Coordinate estimates for key Tamil Nadu textile hubs
    LOCATION_COORDS = {
        'Tiruppur': (11.1085, 77.3411),
        'Coimbatore': (11.0168, 76.9558),
        'Erode': (11.3410, 77.7172),
        'Salem': (11.6643, 78.1460),
        'Chennai': (13.0827, 80.2707),
        'Madurai': (9.9252, 78.1198),
        'Karur': (10.9601, 78.0766),
    }

    @staticmethod
    def calculate_distance(loc1, loc2):
        c1 = AIRecyclerMatcher.LOCATION_COORDS.get(loc1, (11.0, 77.0))
        c2 = AIRecyclerMatcher.LOCATION_COORDS.get(loc2, (11.0, 77.0))
        # Haversine distance formula approximate in km
        lat1, lon1 = c1
        lat2, lon2 = c2
        R = 6371  # radius of Earth in km
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        distance = R * c
        return round(distance, 1)

    @staticmethod
    def get_matches_for_waste(db, waste_item):
        """
        Calculates match score between submitted textile waste and all approved Recyclers/NGOs.
        Returns sorted list of Top 3 recyclers with match scores, distance, and detailed reasons.
        """
        category = waste_item.get('category', 'Mixed Textile Waste')
        weight = float(waste_item.get('weight', 5.0))
        location = waste_item.get('location', 'Tiruppur')
        condition = waste_item.get('condition', 'Good')

        # Fetch all approved or active recyclers
        approved_recyclers = list(db.users.find({'role': 'recycler', 'status': {'$in': ['approved', 'active']}}))
        
        matches = []

        for recycler in approved_recyclers:
            score = 0
            reasons = []

            # 1. Accepted Material Compatibility (Max 40 Points)
            accepted = recycler.get('accepted_materials', [])
            accepted_lower = [m.lower() for m in accepted]
            cat_lower = category.lower()

            material_matched = False
            if any(cat_lower in m or m in cat_lower for m in accepted_lower) or 'all' in accepted_lower or 'mixed' in cat_lower:
                score += 40
                material_matched = True
                reasons.append(f"Accepts {category} materials directly")
            elif recycler.get('org_type') == 'NGO' and condition in ['Good', 'Slightly Damaged']:
                score += 35
                material_matched = True
                reasons.append(f"NGO accepts reusable textile waste in {condition} condition")
            else:
                score += 15
                reasons.append("General textile handling capability")

            # 2. Distance Proximity Score (Max 25 Points)
            recycler_loc = recycler.get('location', 'Tiruppur')
            dist = AIRecyclerMatcher.calculate_distance(location, recycler_loc)
            
            if dist <= 15:
                score += 25
                reasons.append(f"Located nearby (~{dist} km)")
            elif dist <= 40:
                score += 20
                reasons.append(f"Within regional pickup range (~{dist} km)")
            elif dist <= 90:
                score += 12
                reasons.append(f"In neighboring district (~{dist} km)")
            else:
                score += 5
                reasons.append(f"Inter-city pickup available (~{dist} km)")

            # 3. Capacity Verification (Max 20 Points)
            max_cap = float(recycler.get('max_capacity', 1000))
            used_cap = float(recycler.get('current_capacity_used', 0))
            rem_cap = max_cap - used_cap

            if rem_cap >= weight:
                score += 20
                reasons.append(f"Has sufficient operational capacity ({rem_cap:.0f} kg available)")
            else:
                score += 5
                reasons.append("Capacity limited but manageable")

            # 4. Organization Type & Specialization Fit (Max 15 Points)
            org_type = recycler.get('org_type', 'Recycler')
            if 'denim' in cat_lower and 'denim' in recycler.get('name', '').lower():
                score += 15
                reasons.append("Specialized Denim Recycling Facilities")
            elif 'cotton' in cat_lower and 'cotton' in recycler.get('name', '').lower():
                score += 15
                reasons.append("Specialized Cotton Fiber Processing Mill")
            elif condition == 'Good' and org_type == 'NGO':
                score += 15
                reasons.append("High Social Impact Partner for Garment Donation")
            elif org_type == 'Upcycling Unit' and 'scraps' in cat_lower:
                score += 15
                reasons.append("Upcycling Specialist for Fabric Scraps")
            else:
                score += 10
                reasons.append(f"Verified {org_type} Partner")

            match_percentage = min(98, max(45, score))

            matches.append({
                'recycler_id': str(recycler['_id']),
                'name': recycler.get('name', 'Recycler Partner'),
                'org_type': org_type,
                'email': recycler.get('email'),
                'phone': recycler.get('phone', ''),
                'location': recycler_loc,
                'distance_km': dist,
                'match_score': match_percentage,
                'reasons': reasons
            })

        # Sort by match score descending
        matches.sort(key=lambda x: x['match_score'], reverse=True)
        top_matches = matches[:3]
        return top_matches
