"""
Generates 3 realistic mock advertising agency PDFs for RAG testing:
  1. nike_brand_guidelines.pdf
  2. oatly_case_study.pdf
  3. patagonia_case_study.pdf
"""

from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT

OUT = Path("docs")
OUT.mkdir(exist_ok=True)

def make_pdf(filename: str, title: str, sections: list[dict]) -> None:
    doc = SimpleDocTemplate(
        str(OUT / filename), pagesize=A4,
        rightMargin=inch, leftMargin=inch,
        topMargin=inch, bottomMargin=inch
    )
    styles = getSampleStyleSheet()
    body_style = ParagraphStyle(
        "CustomBody", parent=styles["BodyText"],
        fontSize=11, leading=16, spaceAfter=8, alignment=TA_LEFT
    )
    heading_style = ParagraphStyle(
        "CustomHeading", parent=styles["Heading2"],
        fontSize=13, leading=18, spaceBefore=14, spaceAfter=6
    )
    story = [
        Paragraph(title, styles["Title"]),
        Spacer(1, 0.4 * inch),
    ]
    for section in sections:
        story.append(Paragraph(section["heading"], heading_style))
        story.append(Paragraph(section["body"], body_style))
        story.append(Spacer(1, 0.15 * inch))
    doc.build(story)
    print(f"  Created {filename}")


# ─────────────────────────────────────────────────────────────────
# Document 1: Nike Brand Guidelines
# ─────────────────────────────────────────────────────────────────
make_pdf("nike_brand_guidelines.pdf", "Nike Agency Partner Brand Guidelines", [
    {
        "heading": "Brand Overview",
        "body": (
            "Nike is the world's leading athletic footwear and apparel company, built on a singular "
            "belief: if you have a body, you are an athlete. Every piece of communication produced "
            "on behalf of Nike must reflect this democratic, empowering worldview. Nike does not "
            "market to consumers — it speaks to athletes. This distinction is non-negotiable and "
            "must be reflected in every headline, caption, script, and asset produced by agency partners."
        )
    },
    {
        "heading": "Brand Voice",
        "body": (
            "Nike's voice is bold, direct, and empowering. Every word must earn its place on the page. "
            "We write in the active voice at all times. Passive constructions are strictly prohibited. "
            "Nike speaks to athletes as equals — never condescending, never preachy, never tentative. "
            "The brand tone is confident without arrogance, motivational without being coercive. "
            "Approved tone adjectives: Authentic, Gritty, Precise, Human, Urgent, Defiant. "
            "Prohibited tone adjectives: Corporate, Soft, Vague, Inspirational-poster, Humble-brag."
        )
    },
    {
        "heading": "Tagline and Copy Rules",
        "body": (
            "The Nike tagline 'Just Do It' must never be modified, punctuated differently, or used "
            "ironically. Headlines must be three to seven words where possible. Long-form copy should "
            "never exceed three paragraphs. Every piece of copy must answer the question: what does "
            "this athlete gain from reading this? If the copy cannot answer that question, it is rejected. "
            "Sentences should be short. Rhythm matters. Short. Then shorter. Then one word. That is Nike."
        )
    },
    {
        "heading": "Color Palette",
        "body": (
            "Primary palette: Black (#000000) and White (#FFFFFF). These are the dominant colors in "
            "all brand communications. The Volt accent (#CBFF00) may be used sparingly for energy and "
            "emphasis — never as a background across more than 30% of an asset. University Red (#CC0000) "
            "is reserved for Nike Brand Jordan communications only and must not appear in general Nike "
            "campaigns without written approval from the Global Brand team. Orange is a Tier 2 accent "
            "permitted in performance and running categories."
        )
    },
    {
        "heading": "Typography",
        "body": (
            "The primary typeface is Nike Futura ND. For digital executions where Nike Futura ND is "
            "unavailable, Helvetica Neue Bold is the approved substitute. Do not use serif fonts in any "
            "primary headline. Body copy may use Helvetica Neue Regular or Nike Trade Gothic. Font sizes "
            "for headlines: minimum 48pt in print, minimum 32px in digital. Kerning must be set to "
            "optical, never metric. All-caps headlines are required for campaign lead assets. Mixed-case "
            "is permitted for conversational digital copy such as social captions."
        )
    },
    {
        "heading": "Photography and Talent Direction",
        "body": (
            "Nike photography must feature real athletes in authentic training environments. Stock "
            "photography is prohibited without exception. Talent must visibly demonstrate effort — "
            "sweat, motion blur, and physical strain are encouraged where appropriate. The brand "
            "does not use idealized perfection aesthetics. Diversity across age, body type, ethnicity, "
            "and ability is a creative requirement, not a guideline. Every campaign must include "
            "representation of para-athletes unless specifically scoped otherwise. Product must be "
            "featured in use, not on pedestals."
        )
    },
    {
        "heading": "Digital and Social Standards",
        "body": (
            "Instagram captions must not exceed 125 characters before the fold. The first word of "
            "every Instagram caption should be an action verb. TikTok scripts must hook within the "
            "first 1.5 seconds — the first frame is the most important frame. YouTube pre-roll must "
            "communicate the core message before the 5-second skip marker. Nike does not use emoji "
            "in primary campaign copy, though community managers may use them in response threads. "
            "Hashtags are limited to two per post: one campaign hashtag and the brand hashtag #Nike."
        )
    },
])

# ─────────────────────────────────────────────────────────────────
# Document 2: Oatly Case Study
# ─────────────────────────────────────────────────────────────────
make_pdf("oatly_case_study.pdf", "Oatly: Wow No Cow — Campaign Case Study 2021", [
    {
        "heading": "Client and Brief Overview",
        "body": (
            "Client: Oatly AB. Campaign: 'Wow No Cow'. Market: United States, United Kingdom, Germany. "
            "Duration: March to September 2021. Budget: $12 million USD across all markets. "
            "The brief asked for a campaign that would accelerate Oatly's transition from a niche "
            "health-food brand to a mainstream dairy alternative, targeting eco-conscious millennials "
            "aged 24 to 38. The challenge was differentiation in a category rapidly filling with "
            "oat milk competitors including Alpro, Minor Figures, and private-label supermarket brands."
        )
    },
    {
        "heading": "Target Audience",
        "body": (
            "Primary audience: Eco-conscious urban millennials aged 24 to 38, household income above "
            "$55,000, based in major cities. These consumers identify as environmentally aware, are "
            "skeptical of corporate sustainability claims, and respond to humor and self-deprecation "
            "more than authority. They share content based on its entertainment value, not its "
            "informational value. Secondary audience: Flexitarians considering reducing dairy "
            "consumption but not yet committed to plant-based diets. This group required factual "
            "reassurance about taste and nutrition alongside the humor-led creative."
        )
    },
    {
        "heading": "Creative Strategy",
        "body": (
            "The campaign rejected conventional sustainability advertising — no polar bears, no "
            "melting ice caps, no guilt. Instead, 'Wow No Cow' leaned into irreverent humor and "
            "radical transparency about the brand's own imperfections. Key creative territories: "
            "1) Sustainability facts delivered with comedic self-awareness ('This carton is better "
            "for the planet, but we know you don't fully trust us yet, and that's okay'). "
            "2) Taste comparison advertising that acknowledged skepticism head-on. "
            "3) Packaging redesigns that included confessional copy written directly on the box. "
            "The creative tone was anti-corporate by design — handwritten-style fonts, deliberate "
            "typos in social copy, and a CEO appearance in an intentionally awkward Superbowl ad."
        )
    },
    {
        "heading": "Media Mix and Channel Strategy",
        "body": (
            "Out-of-Home: 35% of budget. Large-format urban billboards in New York, London, and Berlin "
            "featuring long-form confessional copy. These broke category norms by using 200-word "
            "billboard texts that rewarded close reading. Podcast Advertising: 20% of budget. "
            "Host-read spots on environmental and culture podcasts with scripted imperfections built in. "
            "Paid Social: 30% of budget across Instagram and TikTok, with a creator program of "
            "150 micro-influencers given creative freedom. Point of Sale: 15% of budget on "
            "redesigned shelf talkers, recipe cards, and refrigerator door clings at Whole Foods "
            "and independent retailers."
        )
    },
    {
        "heading": "Campaign Results",
        "body": (
            "Brand Awareness: 32% lift in unaided brand awareness among primary audience in the US "
            "over the campaign period (baseline 41%, post-campaign 54%). "
            "Purchase Consideration: 28% increase in purchase consideration among millennial segment. "
            "Sales: 18% sales uplift in the US across the campaign period versus the prior year "
            "equivalent period, with particularly strong performance in the Northeast and Pacific Coast. "
            "Social Engagement: Earned media value of $4.2 million generated from organic sharing "
            "of campaign assets, representing a 3.5x return on paid social investment. "
            "The Superbowl CEO spot generated 8.4 million organic views within 48 hours of broadcast."
        )
    },
    {
        "heading": "Key Learnings",
        "body": (
            "1. Radical transparency outperforms polished sustainability claims for this audience segment. "
            "Consumers who are skeptical of green-washing respond to brands that acknowledge their "
            "own limitations. 2. Long-form OOH copy works when the target audience is urban pedestrians "
            "with high media literacy — the format itself became a brand signal. 3. Giving influencers "
            "genuine creative freedom produced more authentic and higher-performing content than "
            "scripted briefs. 4. Humor is not incompatible with a serious sustainability message — "
            "it is often the most effective delivery mechanism for audiences who have tuned out "
            "earnest environmental advertising. 5. CEO visibility in brand communications drove "
            "authenticity perception scores significantly above category benchmarks."
        )
    },
])

# ─────────────────────────────────────────────────────────────────
# Document 3: Patagonia Case Study
# ─────────────────────────────────────────────────────────────────
make_pdf("patagonia_case_study.pdf", "Patagonia: Don't Buy This Jacket — Case Study", [
    {
        "heading": "Background and Context",
        "body": (
            "Client: Patagonia Inc. Campaign: 'Don't Buy This Jacket'. Medium: Full-page advertisement "
            "in The New York Times. Publication Date: Black Friday, November 25, 2011. "
            "Patagonia had spent years building a brand identity around environmental activism "
            "and responsible business practices. By 2011, the brand identified a strategic opportunity "
            "to take its values a step further by actively discouraging overconsumption — including "
            "the purchase of Patagonia's own products. The campaign was conceived internally with "
            "no external agency involvement, reflecting the brand's insistence on authentic "
            "value-led communication."
        )
    },
    {
        "heading": "The Strategic Insight",
        "body": (
            "The insight driving the campaign was counterintuitive: consumers who are aligned with "
            "a brand's values will trust and purchase from that brand more, not less, when the brand "
            "demonstrates genuine commitment to those values — even at apparent commercial cost. "
            "Patagonia's research identified that their core customer segment (outdoor enthusiasts, "
            "environmentally conscious adults aged 28 to 55, household income $90,000+) had a high "
            "skepticism of greenwashing and would respond positively to radical commercial honesty. "
            "The hypothesis: telling people not to buy your product on the highest retail sales day "
            "of the year would generate more trust and long-term loyalty than any promotional campaign."
        )
    },
    {
        "heading": "Campaign Execution",
        "body": (
            "The execution was a single full-page black and white advertisement in The New York Times "
            "on Black Friday 2011. The headline read: 'Don't Buy This Jacket.' Below the headline, "
            "a photograph of Patagonia's bestselling R2 fleece jacket was accompanied by a detailed "
            "environmental breakdown of the resources consumed in its production: 135 liters of water "
            "to make one jacket, two-thirds of its weight in waste generated, 20 pounds of CO2 "
            "emitted in its manufacture and transport. The body copy stated plainly: "
            "'Don't buy what you don't need. Think twice before you buy anything. Work with us to "
            "reimagine a world where we take only what nature can replace.' "
            "No discount, no call to action, no website link. A statement, not a sales pitch."
        )
    },
    {
        "heading": "Results and Business Impact",
        "body": (
            "The campaign generated immediate and extensive earned media coverage across national "
            "and international press, producing an estimated $40 million in earned media value "
            "against a media spend of approximately $125,000 for the NYT placement. "
            "In the paradoxical outcome that validated the strategic hypothesis, Patagonia's "
            "sales increased by 30% in the year following the campaign. The brand's customer "
            "acquisition cost dropped as earned media drove organic consideration. "
            "The campaign is now studied in business schools globally as a case study in "
            "purpose-driven marketing and the counterintuitive economics of values-based brand building. "
            "Patagonia's customer loyalty scores (measured by repeat purchase rate) reached 68% "
            "by the end of 2012, the highest in the outdoor apparel category."
        )
    },
    {
        "heading": "Brand Values Alignment",
        "body": (
            "The 'Don't Buy This Jacket' campaign succeeded because it was not a marketing stunt — "
            "it was a direct expression of Patagonia's operational values. The company had already "
            "committed 1% of sales to environmental causes through its 1% for the Planet program. "
            "It had launched its Worn Wear repair program, encouraging customers to repair rather "
            "than replace garments. It offered lifetime guarantees on all products. "
            "The advertisement was credible precisely because the business practices behind it "
            "were credible. The lesson for brand communicators: values-based campaigns only work "
            "when they reflect genuine business behavior. A values campaign from a brand without "
            "values-aligned operations will be exposed and punished by the same audience it sought to attract."
        )
    },
    {
        "heading": "Lessons for Purpose-Driven Brands",
        "body": (
            "1. Authenticity is validated by behavior, not claims. Patagonia's anti-consumerism "
            "message was believed because the company's supply chain, repair programs, and "
            "ownership structure supported it. 2. The highest commercial risk is often the highest "
            "brand reward. The decision to run an anti-purchase ad on Black Friday appeared "
            "commercially reckless; it produced a 30% sales increase. 3. Trust is a long-term "
            "asset that compounds. Customers who trust a brand become advocates who recruit others. "
            "4. Simplicity of execution amplifies message clarity. One ad, one newspaper, one day. "
            "No campaign ecosystem required. 5. Purpose-driven communication requires organizational "
            "courage — the willingness to accept short-term commercial risk for long-term brand equity."
        )
    },
])

print("\nAll 3 documents created in docs/")
