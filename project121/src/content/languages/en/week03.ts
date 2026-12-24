import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 3 — Variety and precision: sentence variety, precise nouns, adjectives, intensity, verbs. */
export const EN_WEEK_03: Lesson[] = [
  {
    ...META,
    id: 'en-w03-l1',
    week: 3,
    order: 11,
    level: 'intermediate',
    topic: 'Variety and precision',
    title: 'Sentence variety',
    objective: 'Mix short and medium sentences and vary how sentences begin.',
    minutes: 12,
    prerequisites: ['en-w02-l5'],
    explanation:
      "Short sentences are clear, but ten in a row can sound flat. Variety keeps listeners interested: combine two related ideas with 'when', 'instead of' or 'while', and then follow with a short, punchy sentence. Changing how sentences start — with a time, a place or a result — also adds rhythm. Clarity still comes first; vary only when it helps.",
    vocab: [
      {
        id: 'en-w03-l1-p1',
        target: 'When …, …',
        meaning: 'Joins a time or condition to a main idea in one sentence.',
        example: { target: 'When we posted in the evening, the video reached twice as many people.', meaning: 'Combining two ideas.' },
      },
      {
        id: 'en-w03-l1-p2',
        target: 'Instead of …, we …',
        meaning: 'Shows a change of approach in one smooth sentence.',
        example: { target: 'Instead of long tours, we now film 30-second highlights.', meaning: 'Describing a new approach.' },
      },
      {
        id: 'en-w03-l1-p3',
        target: 'The result? …',
        meaning: 'A short question that creates a little suspense before the outcome.',
        example: { target: 'We changed the headline. The result? More calls in one week.', meaning: 'Adding rhythm in speech or scripts.' },
      },
      {
        id: 'en-w03-l1-p4',
        target: 'What surprised me was …',
        meaning: 'A varied opening that highlights the interesting part.',
        example: { target: 'What surprised me was how many viewers watched until the end.', meaning: 'Starting with the key point.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w03-l1-q1',
        prompt: 'Which version has the best rhythm?',
        options: [
          'We tested two ads. We waited a week. We checked results. We chose one.',
          'We tested two ads for a week. The winner was clear: the video with captions.',
          'We tested two ads and waited and checked and chose one and it was the captions one.',
        ],
        answerIndex: 1,
        explanation: 'A medium sentence followed by a short, clear result.',
      },
      {
        kind: 'typed',
        id: 'en-w03-l1-q2',
        prompt: 'Complete: "___ of posting daily, we now post three strong videos a week."',
        answers: ['Instead'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w03-l1-q3',
        prompt: "Combine into two varied sentences: 'We filmed the villa. It was sunset. The light was golden. The video looked expensive.'",
        modelAnswer: 'When we filmed the villa at sunset, the light was golden. The video looked expensive.',
      },
      {
        kind: 'mcq',
        id: 'en-w03-l1-q4',
        prompt: "In a video script, 'The result? …' is useful because it…",
        options: ['creates a brief moment of curiosity', 'makes the sentence formal', 'replaces the main point'],
        answerIndex: 0,
      },
    ],
    speaking: {
      prompt: 'Describe a small change you made at work or at home and what happened. Use at least one "When…" or "Instead of…" sentence and one short result sentence. About 60 seconds.',
      seconds: 60,
    },
    writing: 'Write a four-sentence caption for a property video. Use one long sentence, two medium sentences and one very short one.',
    realLife: 'Read a caption you wrote recently. Can you vary one sentence opening?',
    reviewIds: ['en-w01-l2-p2', 'en-w02-l4-p4'],
    english: {
      examples: [
        { weak: 'I went to the site. I filmed. I came back. I edited.', better: 'After filming at the site, I came straight back to edit.', note: 'Combine steps that belong together.' },
        { weak: 'The engagement went up and that was because of the subtitles, I think.', better: 'Engagement went up. The reason? Subtitles.', note: 'A short question-and-answer adds punch.' },
        { weak: 'We used photos. Now we use videos. Videos are better.', better: 'Instead of photos, we now lead with video — it holds attention longer.', note: '"Instead of" shows the change in one sentence.' },
      ],
      readAloud:
        'When we started this channel, / we posted every day. / Instead of more posts, / we now focus on better ones. / The result? / A smaller list of videos / and a much bigger audience.',
      rewrite: {
        original: 'We made a video. It was about the garden. People liked it. It got many shares. We want to make more.',
        sample: 'Our garden video got far more shares than usual. People clearly liked it, so we plan to make more like it.',
      },
    },
  },
  {
    ...META,
    id: 'en-w03-l2',
    week: 3,
    order: 12,
    level: 'intermediate',
    topic: 'Variety and precision',
    title: "Replacing 'thing' and 'stuff'",
    objective: "Swap vague nouns such as 'thing' and 'stuff' for precise words.",
    minutes: 12,
    prerequisites: ['en-w03-l1'],
    explanation:
      "'Thing' and 'stuff' are useful when you truly cannot find a word, but they make most sentences blurry. Ask yourself: is it an issue, a feature, a task, a detail, a document or equipment? Choosing the right noun makes you sound prepared. If the word does not come, a short pause is better than 'stuff'.",
    vocab: [
      {
        id: 'en-w03-l2-p1',
        target: 'The main issue is …',
        meaning: "Replaces 'the thing is' when you mean a problem.",
        example: { target: 'The main issue is that the video loads slowly on mobile.', meaning: 'Naming a problem.' },
      },
      {
        id: 'en-w03-l2-p2',
        target: 'One key feature is …',
        meaning: "Replaces 'one good thing' when describing a product or property.",
        example: { target: 'One key feature is the private rooftop terrace.', meaning: 'Highlighting a feature.' },
      },
      {
        id: 'en-w03-l2-p3',
        target: 'There are a few details to sort out.',
        meaning: "Replaces 'some stuff to do' for small open points.",
        example: { target: 'The contract is ready, but there are a few details to sort out.', meaning: 'Talking about small open points.' },
      },
      {
        id: 'en-w03-l2-p4',
        target: 'the equipment / the materials',
        meaning: "Replaces 'the stuff' for physical items you need.",
        example: { target: 'Please bring the filming equipment: the gimbal, the mic and two batteries.', meaning: 'Naming physical items.' },
      },
      {
        id: 'en-w03-l2-p5',
        target: 'The next step is …',
        meaning: "Replaces 'the next thing' when talking about a process.",
        example: { target: 'The next step is to get approval from the developer.', meaning: 'Describing a process.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w03-l2-q1',
        prompt: "'The thing is, the landing page is slow.' What is a more precise start?",
        options: ['The stuff is', 'The main issue is', 'The thing about stuff is'],
        answerIndex: 1,
      },
      {
        kind: 'match',
        id: 'en-w03-l2-q2',
        prompt: "Replace each vague phrase with a precise one.",
        pairs: [
          { left: 'a good thing about the flat', right: 'a key feature' },
          { left: 'stuff for the shoot', right: 'the equipment' },
          { left: 'the next thing to do', right: 'the next step' },
          { left: 'some small things to fix', right: 'a few details to sort out' },
        ],
      },
      {
        kind: 'typed',
        id: 'en-w03-l2-q3',
        prompt: 'Complete with one precise noun: "The next ___ is to send the invoice."',
        answers: ['step', 'task'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w03-l2-q4',
        prompt: "Rewrite: 'We need stuff for the event and there are some things wrong with the booth.'",
        modelAnswer: 'We need banners and brochures for the event, and the booth has two problems: the lights and the screen.',
      },
    ],
    speaking: {
      prompt: 'Describe a current project for 60 seconds without using "thing" or "stuff". Mention the main issue, one key feature and the next step.',
      seconds: 60,
    },
    realLife: "Re-read a message before sending it today. Replace any 'thing' or 'stuff' with a precise noun.",
    reviewIds: ['en-w03-l1-p2', 'en-w02-l2-p3', 'en-w01-l3-p5'],
    english: {
      examples: [
        { weak: 'There are many things in the apartment.', better: 'The apartment has built-in wardrobes, a dishwasher and air conditioning.', note: 'List the actual features.' },
        { weak: 'I have stuff to do.', better: 'I have two reports to finish.', note: 'Name the task and quantity.' },
        { weak: 'The thing with the ad is the thing at the end.', better: 'The problem with the ad is the call to action at the end.', note: 'Both "things" become precise nouns.' },
        { weak: 'Send me the stuff.', better: 'Send me the floor plans and the price list.', note: 'Precise nouns save a follow-up message.' },
      ],
      readAloud:
        'The main issue is the lighting. / One key feature of the room / is the floor-to-ceiling window. / There are a few details to sort out, / but the next step is clear: / we reshoot on Thursday.',
      rewrite: {
        original: 'So the thing is, the client wants some stuff changed in the video, like the music thing and some other stuff at the end.',
        sample: 'The client wants two changes to the video: different music and a new ending.',
      },
    },
  },
  {
    ...META,
    id: 'en-w03-l3',
    week: 3,
    order: 13,
    level: 'intermediate',
    topic: 'Variety and precision',
    title: "Beyond 'good' and 'nice'",
    objective: 'Choose precise adjectives instead of general ones like good, nice and bad.',
    minutes: 13,
    prerequisites: ['en-w03-l2'],
    explanation:
      "'Good' and 'nice' are friendly but tell the listener very little. Ask: good in what way? A campaign can be effective, a room spacious, a supplier reliable, a colleague helpful. Precise adjectives make descriptions persuasive, especially in marketing. Choose one strong adjective rather than stacking several.",
    vocab: [
      {
        id: 'en-w03-l3-p1',
        target: 'effective',
        meaning: 'Produces the result you wanted (for ads, methods, campaigns).',
        example: { target: 'The short version of the ad was more effective.', meaning: 'Describing results.' },
      },
      {
        id: 'en-w03-l3-p2',
        target: 'spacious / bright / well-designed',
        meaning: 'Precise property adjectives: lots of space / lots of light / smart layout.',
        example: { target: 'The living room is spacious and bright.', meaning: 'Describing a property.' },
      },
      {
        id: 'en-w03-l3-p3',
        target: 'reliable',
        meaning: 'Can be trusted to deliver consistently (people, suppliers, tools).',
        example: { target: 'Our photographer is reliable — always on time.', meaning: 'Describing a person or service.' },
      },
      {
        id: 'en-w03-l3-p4',
        target: 'impressive',
        meaning: 'Makes people admire it.',
        example: { target: 'The view from the 20th floor is impressive.', meaning: 'Strong positive description.' },
      },
      {
        id: 'en-w03-l3-p5',
        target: 'disappointing / underwhelming',
        meaning: "Precise alternatives to 'bad' when results are lower than expected.",
        example: { target: 'The results were disappointing, so we changed the audience.', meaning: 'Describing weak results politely.' },
      },
    ],
    practice: [
      {
        kind: 'match',
        id: 'en-w03-l3-q1',
        prompt: "Choose the precise adjective for each 'good' or 'bad'.",
        pairs: [
          { left: 'a good ad (it worked)', right: 'effective' },
          { left: 'a good supplier (always delivers)', right: 'reliable' },
          { left: 'a good room (lots of space)', right: 'spacious' },
          { left: 'bad results (lower than hoped)', right: 'disappointing' },
        ],
      },
      {
        kind: 'mcq',
        id: 'en-w03-l3-q2',
        prompt: "Which sentence is the most precise?",
        options: ['The kitchen is nice.', 'The kitchen is modern and well-designed.', 'The kitchen is very very good.'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w03-l3-q3',
        prompt: 'One word: "The view from the rooftop is ___." (it makes people admire it; starts with i)',
        answers: ['impressive'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w03-l3-q4',
        prompt: "Rewrite this review with precise adjectives: 'Nice hotel, good room, nice staff, bad breakfast.'",
        modelAnswer: 'A comfortable hotel with a spacious room and friendly staff, but the breakfast was disappointing.',
      },
    ],
    speaking: {
      prompt: "Describe a place, product or service you used recently for 60 seconds without saying 'good', 'nice' or 'bad'.",
      seconds: 60,
    },
    writing: 'Write a three-sentence property description using at least four precise adjectives.',
    realLife: "Count how many times you say 'nice' or 'good' in one conversation. Choose one precise alternative next time.",
    reviewIds: ['en-w03-l2-p2', 'en-w02-l4-p1'],
    english: {
      examples: [
        { weak: 'The campaign was good.', better: 'The campaign was effective — enquiries doubled.', note: 'Precise adjective + evidence.' },
        { weak: 'He is a nice colleague.', better: 'He is a helpful, patient colleague.', note: 'Describe the quality you actually mean.' },
        { weak: 'The location is very good.', better: 'The location is convenient — close to the metro and schools.', note: '"Convenient" explains why it is good.' },
        { weak: 'The results were bad.', better: 'The results were underwhelming.', note: 'A softer, more professional choice.' },
      ],
      readAloud:
        'The villa is spacious and bright, / with a well-designed open kitchen. / The garden is peaceful, / and the view at sunset is impressive. / It is a reliable choice / for a growing family.',
      rewrite: {
        original: "It's a really nice apartment, the area is good, and the rooms are, like, nice and big.",
        sample: 'It is a bright apartment in a convenient area, with spacious rooms.',
      },
    },
  },
  {
    ...META,
    id: 'en-w03-l4',
    week: 3,
    order: 14,
    level: 'intermediate',
    topic: 'Variety and precision',
    title: "Beyond 'very' and 'a lot'",
    objective: "Express degree and quantity precisely instead of repeating 'very' and 'a lot'.",
    minutes: 12,
    prerequisites: ['en-w03-l3'],
    explanation:
      "'Very' and 'a lot' are often repeated until they lose force. You can choose a stronger adjective (very big → huge), a precise quantity (a lot → around 40), or a degree word such as slightly, noticeably or significantly. Only use numbers you actually know; otherwise words like 'several' or 'plenty of' are honest and clear.",
    vocab: [
      {
        id: 'en-w03-l4-p1',
        target: 'slightly / noticeably / significantly',
        meaning: 'Small / clear / large change. Useful when reporting results.',
        example: { target: 'Clicks rose slightly, but calls rose significantly.', meaning: 'Reporting change precisely.' },
      },
      {
        id: 'en-w03-l4-p2',
        target: 'several / plenty of / a wide range of',
        meaning: 'More precise than "a lot of": a few more than two / more than enough / many different kinds.',
        example: { target: 'The building offers a wide range of facilities.', meaning: 'Describing quantity.' },
      },
      {
        id: 'en-w03-l4-p3',
        target: 'extremely / incredibly',
        meaning: 'Stronger than "very"; use them sparingly so they keep their power.',
        example: { target: 'The launch week was extremely busy.', meaning: 'Strong emphasis.' },
      },
      {
        id: 'en-w03-l4-p4',
        target: 'huge / tiny / packed / exhausted',
        meaning: 'Strong adjectives that already contain "very": very big / very small / very full / very tired.',
        example: { target: 'The open house was packed.', meaning: 'Replacing "very + adjective".' },
      },
      {
        id: 'en-w03-l4-p5',
        target: 'around / roughly + number',
        meaning: 'Gives an honest approximate number instead of "a lot".',
        example: { target: 'Roughly thirty people came to the viewing.', meaning: 'Approximate quantity.' },
      },
    ],
    practice: [
      {
        kind: 'match',
        id: 'en-w03-l4-q1',
        prompt: "Match 'very + adjective' to one strong adjective.",
        pairs: [
          { left: 'very big', right: 'huge' },
          { left: 'very small', right: 'tiny' },
          { left: 'very full', right: 'packed' },
          { left: 'very tired', right: 'exhausted' },
        ],
      },
      {
        kind: 'mcq',
        id: 'en-w03-l4-q2',
        prompt: 'Views went from 1,000 to 1,050. Which word fits?',
        options: ['significantly', 'slightly', 'incredibly'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w03-l4-q3',
        prompt: 'Complete: "The gym offers a wide ___ of classes."',
        answers: ['range', 'variety', 'selection', 'choice'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w03-l4-q4',
        prompt: "Rewrite: 'We got a lot of comments and the video was very very popular and a lot of people shared it.'",
        modelAnswer: 'The video was extremely popular. It received several hundred comments, and plenty of people shared it.',
      },
    ],
    speaking: {
      prompt: "Report on a recent week (work or personal) for 60 seconds. Use at least one degree word (slightly, noticeably, significantly) and avoid 'very' and 'a lot'.",
      seconds: 60,
    },
    realLife: 'In one report or message this week, replace "a lot" with a real number or a precise quantity word.',
    reviewIds: ['en-w03-l3-p1', 'en-w03-l2-p1'],
    english: {
      examples: [
        { weak: 'It was very very hot during the shoot.', better: 'It was scorching during the shoot.', note: 'One strong adjective replaces "very very".' },
        { weak: 'A lot of people came.', better: 'Around fifty people came.', note: 'Approximate numbers are clearer — if you know them.' },
        { weak: 'Sales went up a lot.', better: 'Sales rose noticeably this month.', note: 'A degree word sounds measured and professional.' },
      ],
      readAloud:
        'The open house was packed. / Roughly forty people came, / and several asked for a second visit. / Enquiries rose noticeably / the following week.',
      rewrite: {
        original: 'The new office is very very big and there are a lot of rooms and a lot of light, very nice.',
        sample: 'The new office is huge, with plenty of meeting rooms and lots of natural light.',
      },
    },
  },
  {
    ...META,
    id: 'en-w03-l5',
    week: 3,
    order: 15,
    level: 'intermediate',
    topic: 'Variety and precision',
    title: 'Strong, precise verbs',
    objective: 'Replace general verbs (do, make, get, go) with precise ones and describe a property to a client.',
    minutes: 14,
    prerequisites: ['en-w03-l4'],
    explanation:
      "General verbs like do, make and get are everywhere, but precise verbs carry more meaning in fewer words. 'We did a video' becomes 'We filmed a video'; 'sales went up' becomes 'sales grew'. In marketing, verbs such as highlight, showcase and attract help you sound confident. Today you will use them in a client conversation.",
    vocab: [
      {
        id: 'en-w03-l5-p1',
        target: 'highlight / showcase',
        meaning: 'Draw attention to / display something at its best.',
        example: { target: 'This video showcases the garden and highlights the new kitchen.', meaning: 'Marketing verbs.' },
      },
      {
        id: 'en-w03-l5-p2',
        target: 'attract',
        meaning: 'Bring in interest or people (better than "get people").',
        example: { target: 'The weekend open house attracted young couples.', meaning: 'Describing interest.' },
      },
      {
        id: 'en-w03-l5-p3',
        target: 'launch',
        meaning: 'Start something new publicly (a campaign, product, listing).',
        example: { target: 'We launch the new listing on Monday.', meaning: 'Starting something.' },
      },
      {
        id: 'en-w03-l5-p4',
        target: 'review',
        meaning: 'Look at carefully to check or improve.',
        example: { target: 'Could you review the script before Friday?', meaning: 'Checking something.' },
      },
      {
        id: 'en-w03-l5-p5',
        target: 'boost',
        meaning: 'Increase or improve (also: pay to promote a post).',
        example: { target: 'Adding captions boosted watch time.', meaning: 'Describing improvement.' },
      },
    ],
    practice: [
      {
        kind: 'match',
        id: 'en-w03-l5-q1',
        prompt: 'Replace the general verb with a precise one.',
        pairs: [
          { left: 'do a video', right: 'film a video' },
          { left: 'get more buyers', right: 'attract more buyers' },
          { left: 'start a campaign', right: 'launch a campaign' },
          { left: 'look at the script', right: 'review the script' },
        ],
      },
      {
        kind: 'typed',
        id: 'en-w03-l5-q2',
        prompt: 'One verb: "The drone shots ___ the sea view." (draw attention to; starts with h)',
        answers: ['highlight', 'highlighted'],
      },
      {
        kind: 'mcq',
        id: 'en-w03-l5-q3',
        prompt: 'Which sentence is most precise?',
        options: ['We made the post better.', 'We improved the post with a clearer headline.', 'We did things to the post.'],
        answerIndex: 1,
      },
    ],
    roleplay: [
      {
        id: 'en-w03-l5-n1',
        speaker: 'Client',
        target: 'So, tell me about this apartment.',
        meaning: 'A potential buyer asks for a description.',
        choices: [
          {
            text: "It's a bright two-bedroom apartment on the eighth floor, located near the waterfront.",
            meaning: 'Precise adjectives and location.',
            next: 'en-w03-l5-n2',
            ok: true,
            feedback: 'Clear and specific: size, floor, location.',
          },
          {
            text: "It's nice, it's good, it has a lot of stuff.",
            meaning: 'Vague.',
            next: 'en-w03-l5-n2',
            ok: false,
            feedback: "Replace 'nice', 'good' and 'stuff' with precise details.",
          },
        ],
      },
      {
        id: 'en-w03-l5-n2',
        speaker: 'Client',
        target: 'What makes it special?',
        meaning: 'The client wants the main selling point.',
        choices: [
          {
            text: 'The large balcony is the highlight — it showcases the sea view from morning to evening.',
            meaning: 'Uses precise verbs to describe a feature.',
            next: 'en-w03-l5-n3',
            ok: true,
            feedback: "Strong verbs ('showcases') make the feature vivid.",
          },
          {
            text: 'It has a very very good balcony and a lot of view.',
            meaning: 'Repetitive intensifiers.',
            next: 'en-w03-l5-n3',
            ok: false,
            feedback: "Try a precise verb or adjective instead of 'very very good'.",
          },
        ],
      },
      {
        id: 'en-w03-l5-n3',
        speaker: 'Client',
        target: 'Has there been much interest?',
        meaning: 'The client asks about demand.',
        choices: [
          {
            text: 'Yes. The listing attracted several enquiries in its first week, and two families have booked viewings.',
            meaning: 'Honest, precise quantity.',
            next: null,
            ok: true,
            feedback: 'Precise and honest — no exaggeration.',
          },
          {
            text: 'Everyone wants it! Millions of people! You must decide today!',
            meaning: 'Exaggeration and pressure.',
            next: null,
            ok: false,
            feedback: 'Avoid exaggeration and pressure. Honest, specific information builds trust.',
          },
        ],
      },
    ],
    speaking: {
      prompt: 'Describe a property (real or imagined) to a client for 60–75 seconds. Use at least three precise verbs (highlight, showcase, attract, boost…) and no "nice" or "good".',
      seconds: 75,
    },
    realLife: 'Rewrite the first line of a listing or post you have published, using one strong verb.',
    reviewIds: ['en-w03-l3-p2', 'en-w03-l4-p2', 'en-w02-l4-p3'],
    english: {
      examples: [
        { weak: 'We did a new campaign.', better: 'We launched a new campaign.', note: '"Launched" says it went public.' },
        { weak: 'The video got more people.', better: 'The video attracted a younger audience.', note: 'Precise verb plus precise object.' },
        { weak: 'Can you look at it and make it better?', better: 'Can you review it and tighten the opening?', note: 'Specific verbs tell the person exactly what to do.' },
      ],
      readAloud:
        'This tour showcases the rooftop garden / and highlights the open-plan kitchen. / We launch it on Monday, / and we expect it to attract / families looking for space.',
      rewrite: {
        original: 'We did a thing for the new building and it got a lot of people and made things go up.',
        sample: 'We launched a video for the new building. It attracted strong interest and boosted enquiries.',
      },
    },
  },
];
