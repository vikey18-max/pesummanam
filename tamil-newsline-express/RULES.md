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
- First choice: a photo from the library in `photos/`. Find one with `python3 photos/tne_photos.py find <words>` (English or Tamil words; `list` shows everything) and put `"photo": "lib:<id>"` in the spec; the file and the credit line are filled in from `photos/library.json`. A topic photo illustrates the subject (a filling station for a fuel price story); it must not suggest it shows the actual event. A place photo must be of the place the story is about.
- Allowed sources for new photos: the owner's own photos; Pexels, Unsplash or Pixabay (free licences); Wikimedia Commons files marked Public domain, CC0 or CC BY (print the credit). Not allowed: photos from news sites, agencies, Facebook pages or Google Images; CC BY-SA or "non-commercial" files; AI-made pictures presented as real scenes.
- No identifiable private people, no victims, no children, no bodies or blood. Public figures only from Public domain or CC BY sources.
- When a new photo is added, save it in `photos/` and record it in `photos/CREDITS.md`.
- If no allowed, fitting photo is available, make the card without a photo. Never post a card with a photo whose source is not recorded.

### Adding a photo from Wikimedia Commons (allowed in the owner's network settings since 18 Dec 2026)
- Look in the library first. If nothing fits, find a file on Commons and add it, so the library grows over time:
  `python3 photos/tne_photos.py add <id> "File:<name on Commons>.jpg" "<Tamil label>" "<search tags, English and Tamil>" "<what it shows>" <group>`
  (group is one of topics, north-east, sri-lanka, india-world). The tool refuses anything that is not Public domain, CC0 or CC BY, saves the photo 1600 px wide and rewrites `library.json` and `CREDITS.md`.
- Searching Commons: one request at a time, and the User-Agent must name a contact or Wikimedia answers 429:
  `curl -s -A "TNEPhotoLibrary/1.0 (https://www.facebook.com/TamilNewsLine; https://github.com/vikey18-max/pesummanam)" --get "https://commons.wikimedia.org/w/api.php" --data-urlencode "action=query" --data-urlencode "generator=search" --data-urlencode "gsrsearch=filetype:bitmap -haslicense:attribution-same-license <words>" --data-urlencode "gsrnamespace=6" --data-urlencode "gsrlimit=50" --data-urlencode "prop=imageinfo" --data-urlencode "iiprop=url|size|extmetadata" --data-urlencode "iiextmetadatafilter=LicenseShortName|Artist" --data-urlencode "format=json"`
- Wikimedia limits requests from this workspace's shared address. On "429" wait the number of seconds in the `retry-after` header and try again; on "cirrussearch-too-busy-error" wait 20 seconds. Do not try other routes around the limit. If it does not clear in a few minutes, use a library photo or make the card without a photo.
- Photos download from `upload.wikimedia.org` only (the `thumb.wikimedia.org` links the API returns are not reachable; the tool swaps the host).
- Look at the photo before using it: it must clearly show the topic, with no identifiable private people, and no date stamp or watermark in the part the card shows.
- Still missing from the library on 18 Dec 2026 (add when a story needs them): money (modern rupee notes), gold, gas cylinders, electricity, water, bread, rice, vegetables, Parliament, Central Bank, courts, police, school, exams, medicine, airport, port, tea estate, paddy, cricket, Batticaloa, Vavuniya, Kilinochchi, Mullaitivu.
