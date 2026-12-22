# Pricing and customer evidence

**Start with category benchmarks.** Electronics (490 products), Home & Kitchen (448) and Computers & Accessories (375) make up 97.2% of the 1,351-product sample. Their median prices are ₹1,384, ₹1,199 and ₹399. A single price threshold would mix different product assortments. Compare within subcategories before proposing changes.

**Test discounts separately from customer satisfaction.** Across 1,350 rated products the Pearson correlation between advertised discount and rating was −0.162. Category correlations ranged from −0.240 in Home & Kitchen to −0.102 in Computers & Accessories among the three largest groups. These weak associations cannot establish whether discounts affect customer satisfaction. Price lab estimates offer prices only. A pricing decision would also need cost, volume and conversion data.

**Check the evidence behind high ratings.** Eleven products rated at least 4.5 have fewer than 100 ratings. Review these separately from products with thousands of ratings. The 100-rating cutoff is a review heuristic. Weighted ratings emphasize frequently rated products and do not represent unique buyers.

**Investigate extremes.** Query 09 identifies 132 high-price observations above the category upper quartile plus 1.5 times its interquartile range in categories with at least 20 products. Check product type and pack size before treating these as errors. No advertised discount differed from the calculated discount by more than one percentage point.

## Reconciliation

1,465 source rows contain 1,351 distinct IDs. There are 92 repeated IDs and 114 excess rows. Retain the row with the largest known rating count, then highest rating and deterministic category and price sorting. No identifier was lost. Multi-category listings therefore count once. One malformed rating and two absent counts remain null. Price range is ₹39–₹77,990.

Low evidence means fewer than 100 ratings, medium means 100–999, and high means 1,000 or more. Unknown counts remain separate. Savings are differences from advertised list prices, not verified historical price cuts.
