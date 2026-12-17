# Tamil Newsline Express: daily card rules (set by the owner, 18 Dec 2026)

Page: Facebook "Tamil NewsLine Express", Windsor.ai connector `facebook_organic`, account id 100889932808249.

## What goes out each day
1. Headlines card, 7:30 am Sri Lanka time: the 3 most impactful stories only.
2. Financial card, 8:15 am: one money story that directly affects ordinary people.
3. Breaking card, late afternoon (about 15 minutes after it is made): one breaking story of the day that directly affects people.

## Choosing stories
- "Directly affects people" means the reader has to do something or will feel it: prices (fuel, gas, electricity, water, bread, rice, bus and train fares), taxes and fees, exchange rate and gold price moves, bank and loan rules, salaries, pensions and welfare payments (Aswesuma), job and exam notices, deadlines, weather and disaster warnings, road and train closures, power and water cuts, health alerts, scam warnings, visa and passport rules.
- Highly impactful for headlines: affects many people in Sri Lanka or Tamils in particular (North, East, hill country, diaspora), or is a major national decision. Skip routine political statements, court-date updates, celebrity news and minor crime.
- Every fact must appear in at least two independent news sites, or come from the official body itself (Department of Meteorology, Central Bank, Ceylon Petroleum Corporation, a ministry, police media). If it cannot be confirmed, do not use it.
- Do not accuse a named person of a crime. Only report an arrest, charge or verdict as stated by police or a court, and say who said it.
- No deaths of children, no suicide details, no graphic detail, no ethnic or religious blame.
- If there is no qualifying story for a card, skip that card that day. Never fill with a weak story.
- Check `topics-log.md` so a story is not repeated, then add a line for each story used.

## Writing
- Tamil, modern script only. Plain words, no exaggeration ("அதிர்ச்சி", "பரபரப்பு" are not used).
- Name the source on the card and in the caption.
- Caption: the facts in 2 to 4 short sentences, what the reader should do if anything, one question to invite comments, 3 to 4 hashtags.

## Making and posting
- `python3 make_tne.py spec.json out.png` (see the top of that file for the spec). Fonts: run `npm i @fontsource/oswald @fontsource/archivo @fontsource/noto-sans-tamil` in this folder first.
- Look at each PNG before posting: no cut-off text, and no old-style Tamil letter shapes (if Tamil shows in a different, thinner font, the Tamil font did not load; fix it and render again).
- Save the PNG and spec under `tamil-newsline-express/YYYY-MM-DD/`, commit and push to `main`, then schedule a photo post with the link `https://raw.githubusercontent.com/vikey18-max/pesummanam/main/tamil-newsline-express/YYYY-MM-DD/<file>.png`. Facebook needs the time at least 10 minutes ahead. Times are given to Facebook in UTC (Sri Lanka time minus 5 hours 30 minutes).
- Before scheduling, list the page's scheduled posts and do not make a second card of the same type for the same day.

## Photos (owner's request, 18 Dec 2026: every card should carry a picture)
- Add `"photo"` and `"credit"` to the spec; the picture fills the top of the card. With a photo, a story card takes at most 2 points and a headline of 3 lines or fewer.
- First choice: a fitting topic photo from `photos/` (see `photos/CREDITS.md`). A topic photo illustrates the subject (a fuel pump for a fuel price story); it must not suggest it shows the actual event.
- Allowed sources for new photos: the owner's own photos; Pexels, Unsplash or Pixabay (free licences); Wikimedia Commons files marked Public domain, CC0 or CC BY (print the credit). Not allowed: photos from news sites, agencies, Facebook pages or Google Images; CC BY-SA or "non-commercial" files; AI-made pictures presented as real scenes.
- No identifiable private people, no victims, no children, no bodies or blood. Public figures only from Public domain or CC BY sources.
- When a new photo is added, save it in `photos/` and record it in `photos/CREDITS.md`.
- If no allowed, fitting photo is available, make the card without a photo. Never post a card with a photo whose source is not recorded.

### Getting a photo from Wikimedia Commons (allowed in the owner's network settings since 18 Dec 2026)
- Look in `photos/` first. If no topic photo fits, fetch one and add it to the library, so the library grows over time.
- Search (one request at a time, with a descriptive User-Agent; stop if the API answers "too many requests"):
  `curl -s -A "TNE-cards/1.0 (Facebook page photo library)" "https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrsearch=filetype:bitmap+haslicense:unrestricted+<words>&gsrnamespace=6&gsrlimit=8&prop=imageinfo&iiprop=url|size|extmetadata&iiextmetadatafilter=LicenseShortName|Artist&iiurlwidth=1600&format=json"`
- Use only results whose LicenseShortName is Public domain, CC0 or CC BY (any version). Skip CC BY-SA and anything else. Pick a landscape photo at least 1200 px wide, then download its `thumburl` with the same User-Agent.
- Look at the photo before using it: it must clearly show the topic, with no identifiable private people.
- Credit line on the card: `படம்: <Artist> / Wikimedia Commons (<licence>)`; for public domain, `படம்: Wikimedia Commons`.
- Both `commons.wikimedia.org` and `upload.wikimedia.org` must be reachable. If the download is blocked, make the card without a photo and say so in the report.
