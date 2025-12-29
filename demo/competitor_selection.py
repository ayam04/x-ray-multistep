import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import random
from xray import XRaySession
from demo.mock_data import MOCK_PRODUCTS, REFERENCE_PRODUCT


def generate_keywords(product: dict) -> dict:
    title_words = product["title"].lower().split()
    keywords = []
    
    base_keywords = []
    if "steel" in title_words or "stainless" in title_words:
        base_keywords.append("stainless steel")
    if "insulated" in title_words:
        base_keywords.append("insulated")
    if "bottle" in title_words:
        base_keywords.append("water bottle")
    
    for size in ["32oz", "26oz", "24oz", "40oz"]:
        if size in product["title"].lower():
            base_keywords.append(size)
            break
    
    keywords = [" ".join(base_keywords)]
    if len(base_keywords) > 1:
        keywords.append(f"{base_keywords[0]} {base_keywords[-1]}")
    
    return {
        "keywords": keywords,
        "model": "demo-simulated",
        "reasoning": f"Extracted key attributes: {', '.join(base_keywords)}"
    }


def search_candidates(keyword: str, limit: int = 50) -> dict:
    keyword_lower = keyword.lower()
    scored_products = []
    
    for product in MOCK_PRODUCTS:
        score = 0
        title_lower = product["title"].lower()
        for word in keyword_lower.split():
            if word in title_lower:
                score += 1
        if score > 0:
            scored_products.append((score, product))
    
    scored_products.sort(key=lambda x: (-x[0], -x[1]["reviews"]))
    candidates = [p for _, p in scored_products[:limit]]
    
    return {
        "total_results": len(MOCK_PRODUCTS) * 50,
        "candidates_fetched": len(candidates),
        "candidates": candidates,
        "reasoning": f"Fetched top {len(candidates)} results by relevance; {len(MOCK_PRODUCTS) * 50} total matches found"
    }


def apply_filters(candidates: list, reference: dict, session: XRaySession) -> dict:
    min_price = reference["price"] * 0.5
    max_price = reference["price"] * 2.0
    min_rating = 3.8
    min_reviews = 100
    
    session.set_filters({
        "price_range": {"min": round(min_price, 2), "max": round(max_price, 2), "rule": "0.5x - 2x of reference price"},
        "min_rating": {"value": min_rating, "rule": f"Must be at least {min_rating} stars"},
        "min_reviews": {"value": min_reviews, "rule": f"Must have at least {min_reviews} reviews"}
    })
    
    qualified = []
    
    for candidate in candidates:
        price_passed = min_price <= candidate["price"] <= max_price
        rating_passed = candidate["rating"] >= min_rating
        reviews_passed = candidate["reviews"] >= min_reviews
        is_qualified = price_passed and rating_passed and reviews_passed
        
        filter_results = {
            "price_range": {
                "passed": price_passed,
                "detail": f"${candidate['price']} {'is within' if price_passed else 'is outside'} ${min_price:.2f}-${max_price:.2f}"
            },
            "min_rating": {
                "passed": rating_passed,
                "detail": f"{candidate['rating']} {'≥' if rating_passed else '<'} {min_rating}"
            },
            "min_reviews": {
                "passed": reviews_passed,
                "detail": f"{candidate['reviews']} {'≥' if reviews_passed else '<'} {min_reviews}"
            }
        }
        
        session.add_evaluation(
            id=candidate["asin"],
            label=candidate["title"],
            metrics={"price": candidate["price"], "rating": candidate["rating"], "reviews": candidate["reviews"]},
            filter_results=filter_results,
            qualified=is_qualified
        )
        
        if is_qualified:
            qualified.append(candidate)
    
    return {
        "total_evaluated": len(candidates),
        "passed": len(qualified),
        "failed": len(candidates) - len(qualified),
        "qualified_candidates": qualified,
        "reasoning": f"Applied price, rating, and review filters. {len(qualified)} of {len(candidates)} candidates qualified."
    }


def rank_and_select(candidates: list, reference: dict, session: XRaySession) -> dict:
    def calculate_score(candidate):
        max_reviews = max(c["reviews"] for c in candidates) if candidates else 1
        review_score = candidate["reviews"] / max_reviews
        rating_score = (candidate["rating"] - 3.0) / 2.0
        price_diff = abs(candidate["price"] - reference["price"]) / reference["price"]
        price_score = max(0, 1 - price_diff)
        
        return {
            "review_count_score": round(review_score, 2),
            "rating_score": round(rating_score, 2),
            "price_proximity_score": round(price_score, 2),
            "total": round(review_score * 0.5 + rating_score * 0.3 + price_score * 0.2, 2)
        }
    
    scored = [(calculate_score(c), c) for c in candidates]
    scored.sort(key=lambda x: -x[0]["total"])
    
    for rank, (scores, candidate) in enumerate(scored, 1):
        session.add_evaluation(
            id=candidate["asin"],
            label=candidate["title"],
            metrics={"price": candidate["price"], "rating": candidate["rating"], "reviews": candidate["reviews"]},
            filter_results={
                "review_score": {"passed": True, "detail": f"Score: {scores['review_count_score']}"},
                "rating_score": {"passed": True, "detail": f"Score: {scores['rating_score']}"},
                "price_score": {"passed": True, "detail": f"Score: {scores['price_proximity_score']}"},
            },
            qualified=(rank == 1)
        )
    
    winner = scored[0][1] if scored else None
    winner_score = scored[0][0] if scored else None
    
    return {
        "ranked_count": len(scored),
        "selected": winner,
        "selection_reason": f"Highest score ({winner_score['total']}) - top review count with strong rating" if winner else "No candidates",
        "reasoning": f"Ranked {len(candidates)} candidates by weighted score. Selected {winner['title'] if winner else 'none'}."
    }


def run_competitor_selection():
    with XRaySession("competitor-selection") as session:
        with session.step("keyword_generation", {"product": REFERENCE_PRODUCT}):
            result = generate_keywords(REFERENCE_PRODUCT)
            session.set_output({
                "keywords": result["keywords"],
                "model": result["model"]
            })
            session.set_reasoning(result["reasoning"])
            keywords = result["keywords"]
        
        with session.step("candidate_search", {"keyword": keywords[0], "limit": 50}):
            result = search_candidates(keywords[0])
            session.set_output({
                "total_results": result["total_results"],
                "candidates_fetched": result["candidates_fetched"],
                "candidates": result["candidates"]
            })
            session.set_reasoning(result["reasoning"])
            candidates = result["candidates"]
        
        with session.step("apply_filters", {
            "candidates_count": len(candidates),
            "reference_product": REFERENCE_PRODUCT
        }):
            result = apply_filters(candidates, REFERENCE_PRODUCT, session)
            session.set_output({
                "total_evaluated": result["total_evaluated"],
                "passed": result["passed"],
                "failed": result["failed"]
            })
            session.set_reasoning(result["reasoning"])
            qualified = result["qualified_candidates"]
        
        with session.step("rank_and_select", {
            "candidates_count": len(qualified),
            "reference_product": REFERENCE_PRODUCT
        }):
            result = rank_and_select(qualified, REFERENCE_PRODUCT, session)
            session.set_output({
                "selected_competitor": result["selected"],
                "selection_reason": result["selection_reason"]
            })
            session.set_reasoning(result["reasoning"])
        
        print(f"Trace saved: {session.get_trace_id()}")
        print(f"Selected competitor: {result['selected']['title'] if result['selected'] else 'None'}")
        return session.get_trace_id()


if __name__ == "__main__":
    run_competitor_selection()
