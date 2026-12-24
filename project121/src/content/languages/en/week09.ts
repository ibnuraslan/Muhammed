import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 9 — Opinions: polite opinions, evidence, disagreement, comparing options, recommending. */
export const EN_WEEK_09: Lesson[] = [
  {
    ...META,
    id: 'en-w09-l1',
    week: 9,
    order: 41,
    level: 'upper-intermediate',
    topic: 'Opinions and discussion',
    title: 'Giving opinions politely',
    objective: 'Share opinions clearly and politely, with the right level of certainty.',
    minutes: 12,
    prerequisites: ['en-w08-l5'],
    explanation:
      "An opinion sounds confident when it is clear, and polite when it leaves space for others. Phrases like 'In my view' and 'I'd say' signal that this is your opinion, not a fact. You can show your level of certainty: 'I'm convinced' (very sure), 'I tend to think' (fairly sure), 'I'm not completely sure, but' (unsure). Then state the opinion in a full, finished sentence.",
    vocab: [
      {
        id: 'en-w09-l1-p1',
        target: 'In my view, …',
        meaning: 'A clear, neutral opinion opener.',
        example: { target: 'In my view, video tours are essential for every listing.', meaning: 'Stating an opinion.' },
      },
      {
        id: 'en-w09-l1-p2',
        target: "I'd say …",
        meaning: 'A relaxed, conversational way to give an opinion or estimate.',
        example: { target: "I'd say the second design is stronger.", meaning: 'Casual opinion.' },
      },
      {
        id: 'en-w09-l1-p3',
        target: 'I tend to think …',
        meaning: 'Shows a fairly sure but open opinion.',
        example: { target: 'I tend to think shorter captions work better for our audience.', meaning: 'Moderate certainty.' },
      },
      {
        id: 'en-w09-l1-p4',
        target: "I'm not completely sure, but …",
        meaning: 'Shows honest uncertainty while still giving a view.',
        example: { target: "I'm not completely sure, but I think evenings are our best time to post.", meaning: 'Low certainty.' },
      },
      {
        id: 'en-w09-l1-p5',
        target: "I'm convinced (that) …",
        meaning: 'Shows strong certainty.',
        example: { target: "I'm convinced that replying quickly wins clients.", meaning: 'High certainty.' },
      },
    ],
    practice: [
      {
        kind: 'match',
        id: 'en-w09-l1-q1',
        prompt: 'Match each phrase to its level of certainty.',
        pairs: [
          { left: "I'm convinced that …", right: 'Very sure' },
          { left: 'I tend to think …', right: 'Fairly sure' },
          { left: "I'm not completely sure, but …", right: 'Unsure' },
          { left: 'In my view, …', right: 'Neutral opinion' },
        ],
      },
      {
        kind: 'mcq',
        id: 'en-w09-l1-q2',
        prompt: 'Which opinion is clear and polite?',
        options: [
          'Your idea is wrong.',
          'In my view, the shorter version will hold attention better.',
          'I mean, like, maybe, I don\'t know, it could be, kind of…',
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w09-l1-q3',
        prompt: 'Complete: "In my ___, we should focus on one platform first."',
        answers: ['view', 'opinion'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w09-l1-q4',
        prompt: 'Give your opinion on "Should agents show their face in videos?" using three different opinion phrases.',
        modelAnswer: "In my view, yes — people trust a face more than a logo. I tend to think viewers remember agents who appear regularly. I'm not completely sure it works for every market, but it is worth testing.",
      },
    ],
    speaking: {
      prompt: 'Give your opinion for 90 seconds on: "Is it better to post every day or to post less but with higher quality?" Use at least three opinion phrases and show your level of certainty.',
      seconds: 90,
    },
    realLife: 'In your next discussion, state your opinion with "In my view…" in one finished sentence before adding details.',
    reviewIds: ['en-w08-l1-p2', 'en-w04-l2-p2', 'en-w06-l2-p5'],
    english: {
      examples: [
        { weak: 'I think, I think, I mean, maybe it is good, the idea.', better: 'I tend to think the idea will work.', note: 'One phrase, one clear opinion.' },
        { weak: 'That is wrong.', better: 'I see it a little differently.', note: 'Softer, still clear.' },
        { weak: 'Everyone knows video is better.', better: "In my view, video is more engaging than photos.", note: 'Present opinions as opinions.' },
      ],
      readAloud:
        "In my view, / quality matters more than quantity. / I tend to think / our audience notices good lighting / and clear sound. / I'm not completely sure / about the best posting time, / but evenings look promising.",
      rewrite: {
        original: 'I mean, like, I think maybe, you know, the posting every day is, kind of, not that good, basically, I don\'t know.',
        sample: "In my view, posting every day isn't necessary. I'd rather post three strong videos a week.",
      },
    },
  },
  {
    ...META,
    id: 'en-w09-l2',
    week: 9,
    order: 42,
    level: 'upper-intermediate',
    topic: 'Opinions and discussion',
    title: 'Supporting your opinion with evidence',
    objective: 'Back up an opinion with experience, examples or data you actually have.',
    minutes: 13,
    prerequisites: ['en-w09-l1'],
    explanation:
      "An opinion with support is more persuasive. You can support it with personal experience ('In my experience'), an example ('A good example is'), or real data ('Based on last month's results'). Use only evidence you really have — honesty is part of clear communication. One strong piece of support beats five weak ones.",
    vocab: [
      {
        id: 'en-w09-l2-p1',
        target: 'In my experience, …',
        meaning: 'Supports an opinion with what you have seen yourself.',
        example: { target: 'In my experience, buyers ask about parking before anything else.', meaning: 'Personal evidence.' },
      },
      {
        id: 'en-w09-l2-p2',
        target: 'A good example is …',
        meaning: 'Introduces a specific example.',
        example: { target: 'A good example is the garden video we posted in May.', meaning: 'Example.' },
      },
      {
        id: 'en-w09-l2-p3',
        target: "Based on …, …",
        meaning: 'Shows what your opinion is built on (results, feedback, research you read).',
        example: { target: "Based on last month's results, the evening posts perform better.", meaning: 'Data-based support.' },
      },
      {
        id: 'en-w09-l2-p4',
        target: 'For instance, …',
        meaning: 'A slightly more formal "for example".',
        example: { target: 'Small details matter. For instance, a tidy entrance makes a strong first impression.', meaning: 'Example.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w09-l2-q1',
        prompt: 'You think captions help, but you have no data. What is the honest support?',
        options: [
          '"Studies show captions increase views by 300%."',
          '"In my experience, our captioned videos get more comments."',
          '"Everybody knows it."',
        ],
        answerIndex: 1,
        explanation: 'Only cite data you actually have. Personal experience is honest support.',
      },
      {
        kind: 'typed',
        id: 'en-w09-l2-q2',
        prompt: 'Complete: "In my ___, clients prefer a phone call to an email."',
        answers: ['experience'],
      },
      {
        kind: 'typed',
        id: 'en-w09-l2-q3',
        prompt: 'Complete: "A good ___ is the video we made for the beach villa."',
        answers: ['example'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w09-l2-q4',
        prompt: 'Write an opinion about your work and support it with one piece of experience and one example.',
        modelAnswer: 'In my view, replying to comments is as important as posting. In my experience, people who get a reply often send a private message afterwards. A good example is a buyer last month who asked a question under a video and booked a viewing the same day.',
      },
    ],
    speaking: {
      prompt: 'Choose an opinion you hold about marketing, your city or learning English. Explain it for 90 seconds with at least two kinds of support (experience, example, results).',
      seconds: 90,
    },
    realLife: 'Before your next suggestion at work, prepare one piece of real evidence to support it.',
    reviewIds: ['en-w09-l1-p1', 'en-w05-l5-p3', 'en-w06-l1-p2'],
    english: {
      examples: [
        { weak: 'It is better because it is better.', better: 'It is better because, in my experience, clients respond faster.', note: 'Give a real reason.' },
        { weak: 'Many many people say this.', better: 'Several clients told us this during viewings.', note: 'Be precise about the source.' },
        { weak: 'Like, for example, things, stuff.', better: 'For instance, the kitchen photos received the most saves.', note: 'A concrete example.' },
      ],
      readAloud:
        "I'd recommend shorter videos. / In my experience, / viewers leave after about a minute. / A good example / is our lakeside tour: / the short version / had far more complete views.",
      rewrite: {
        original: 'I think emails are, like, not good, because, you know, people don\'t read them and stuff, everybody knows it, basically.',
        sample: "I don't think email is our best channel. In my experience, clients reply much faster on messaging apps.",
      },
    },
  },
  {
    ...META,
    id: 'en-w09-l3',
    week: 9,
    order: 43,
    level: 'upper-intermediate',
    topic: 'Opinions and discussion',
    title: 'Disagreeing politely',
    objective: 'Disagree respectfully: acknowledge, contrast, explain.',
    minutes: 14,
    prerequisites: ['en-w09-l2'],
    explanation:
      "Polite disagreement has three steps: acknowledge the other view, signal your different view, and give a reason. This keeps relationships strong and makes your point easier to hear. Keep your voice calm and your sentences short. It is fine to pause before you disagree — it shows you are thinking, not reacting.",
    vocab: [
      {
        id: 'en-w09-l3-p1',
        target: 'I see your point, but …',
        meaning: 'Acknowledges the other view before disagreeing.',
        example: { target: 'I see your point, but I think the price is too high for this area.', meaning: 'Polite disagreement.' },
      },
      {
        id: 'en-w09-l3-p2',
        target: "That's a fair point. However, …",
        meaning: 'Accepts part of the argument, then adds your concern.',
        example: { target: "That's a fair point. However, the budget only covers one shoot.", meaning: 'Partial agreement.' },
      },
      {
        id: 'en-w09-l3-p3',
        target: 'I see it slightly differently.',
        meaning: 'A gentle way to signal disagreement.',
        example: { target: 'I see it slightly differently. For me, the location matters more than the size.', meaning: 'Gentle disagreement.' },
      },
      {
        id: 'en-w09-l3-p4',
        target: "I'm not sure I agree.",
        meaning: 'A clear but soft disagreement.',
        example: { target: "I'm not sure I agree. Our audience is mostly on mobile.", meaning: 'Soft disagreement.' },
      },
      {
        id: 'en-w09-l3-p5',
        target: 'Could we look at it another way?',
        meaning: 'Invites a different perspective without saying "you\'re wrong".',
        example: { target: 'Could we look at it another way? What if we test both versions?', meaning: 'Redirecting.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w09-l3-q1',
        prompt: 'Which response disagrees politely?',
        options: ["No. That's a bad idea.", "That's a fair point. However, I'm worried about the timing.", "Whatever, do what you want."],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w09-l3-q2',
        prompt: 'Complete: "I see your ___, but I think we need more data."',
        answers: ['point'],
      },
      {
        kind: 'typed',
        id: 'en-w09-l3-q3',
        prompt: 'Complete: "I see it slightly ___."',
        answers: ['differently'],
      },
    ],
    roleplay: [
      {
        id: 'en-w09-l3-n1',
        speaker: 'Colleague',
        target: "I think we should stop making videos. Photos are cheaper and faster.",
        meaning: 'A colleague proposes something you disagree with.',
        choices: [
          {
            text: "I see your point — photos are definitely faster. However, our videos bring in more enquiries.",
            meaning: 'Acknowledge, contrast, reason.',
            next: 'en-w09-l3-n2',
            ok: true,
            feedback: 'Respectful and backed by a reason.',
          },
          {
            text: "That's a terrible idea.",
            meaning: 'Blunt, no reason.',
            next: 'en-w09-l3-n2',
            ok: false,
            feedback: 'Too direct. Acknowledge the point, then give your reason.',
          },
        ],
      },
      {
        id: 'en-w09-l3-n2',
        speaker: 'Colleague',
        target: 'Maybe, but they take so much time. We are always behind schedule.',
        meaning: 'The colleague adds a concern.',
        choices: [
          {
            text: "That's a fair point. Could we look at it another way? What if we make shorter videos with a simple template?",
            meaning: 'Accepts the concern and suggests a solution.',
            next: 'en-w09-l3-n3',
            ok: true,
            feedback: 'You turned disagreement into a constructive idea.',
          },
          {
            text: 'No, no, no, you are wrong, videos are better, everybody knows.',
            meaning: 'Repeats disagreement without listening.',
            next: 'en-w09-l3-n3',
            ok: false,
            feedback: 'Listen to the concern and respond to it.',
          },
        ],
      },
      {
        id: 'en-w09-l3-n3',
        speaker: 'Colleague',
        target: 'Hmm. Shorter videos could work. How short?',
        meaning: 'The colleague is open to compromise.',
        choices: [
          {
            text: "I'd say around 30 seconds. Shall we test it for two weeks and compare the results?",
            meaning: 'Specific suggestion and a fair test.',
            next: null,
            ok: true,
            feedback: 'A clear proposal that respects both views.',
          },
          {
            text: 'Short, like, you know, not long, whatever.',
            meaning: 'Vague.',
            next: null,
            ok: false,
            feedback: 'Give a specific suggestion.',
          },
        ],
      },
    ],
    speaking: {
      prompt: 'Respond to this opinion for 60–90 seconds, disagreeing politely: "Working from home is always less productive than working in the office." Acknowledge, contrast, give a reason and suggest a middle ground.',
      seconds: 90,
    },
    realLife: 'Next time you disagree, start with "I see your point, but…" or "That\'s a fair point. However…".',
    reviewIds: ['en-w04-l2-p1', 'en-w09-l2-p1', 'en-w09-l1-p2'],
    english: {
      examples: [
        { weak: 'No, you are wrong.', better: "I'm not sure I agree. Here's why.", note: 'Soft signal, then a reason.' },
        { weak: 'But, but, but, like, no…', better: '(pause) I see it slightly differently.', note: 'A pause first keeps it calm.' },
        { weak: 'Your idea is bad, mine is good.', better: 'Could we look at it another way? What if we combine both ideas?', note: 'Invite collaboration.' },
      ],
      readAloud:
        "I see your point. / Photos are faster to produce. / However, / videos give buyers a better feel for the space. / Could we look at it another way? / What if we test both / for two weeks?",
      rewrite: {
        original: 'No, I mean, like, that is not right, you know, because, um, the videos are better, I think, and stuff, so no.',
        sample: "I see your point, but I disagree. I think videos are more effective because they show the space better.",
      },
    },
  },
  {
    ...META,
    id: 'en-w09-l4',
    week: 9,
    order: 44,
    level: 'upper-intermediate',
    topic: 'Opinions and discussion',
    title: 'Comparing options',
    objective: 'Compare two options clearly using comparatives, advantages and downsides.',
    minutes: 13,
    prerequisites: ['en-w09-l3'],
    explanation:
      "Many work discussions are about choosing between options: two platforms, two designs, two properties. A clear comparison names each option's main advantage and main downside, then compares them directly. Keep the structure balanced: option A, option B, then the key difference.",
    vocab: [
      {
        id: 'en-w09-l4-p1',
        target: 'Compared with …, …',
        meaning: 'Introduces a direct comparison.',
        example: { target: 'Compared with the city flat, the suburban house offers much more space.', meaning: 'Comparing.' },
      },
      {
        id: 'en-w09-l4-p2',
        target: 'The advantage of … is (that) …',
        meaning: "Names an option's strength.",
        example: { target: 'The advantage of reels is that they reach new viewers quickly.', meaning: 'Advantage.' },
      },
      {
        id: 'en-w09-l4-p3',
        target: 'The downside is (that) …',
        meaning: "Names an option's weakness.",
        example: { target: 'The downside is that they disappear from feeds quickly.', meaning: 'Disadvantage.' },
      },
      {
        id: 'en-w09-l4-p4',
        target: 'The key difference is …',
        meaning: 'Highlights the most important contrast.',
        example: { target: 'The key difference is the commute time.', meaning: 'Main difference.' },
      },
      {
        id: 'en-w09-l4-p5',
        target: 'Both options …',
        meaning: 'States something the options share.',
        example: { target: 'Both options fit the budget.', meaning: 'Similarity.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w09-l4-q1',
        prompt: 'Choose the correct comparative: "The new office is ___ than the old one."',
        options: ['more bright', 'brighter', 'most bright'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w09-l4-q2',
        prompt: 'Complete: "The ___ is that the commute is longer." (a weakness)',
        answers: ['downside', 'disadvantage', 'drawback'],
      },
      {
        kind: 'typed',
        id: 'en-w09-l4-q3',
        prompt: 'Complete: "___ with last year, the budget is smaller."',
        answers: ['Compared'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w09-l4-q4',
        prompt: 'Compare two ways to advertise a property (e.g. social media ads vs. property websites) in four or five sentences.',
        modelAnswer: 'Both options can bring serious buyers. The advantage of social media ads is that we can target people by interest and location. The downside is that some viewers are just browsing. Compared with social ads, property websites attract people who are actively searching. The key difference is intent: website visitors are usually ready to act.',
      },
    ],
    speaking: {
      prompt: 'Compare two options for 90 seconds (two cities, two phones, two platforms for your channel). Give one advantage and one downside for each, then name the key difference.',
      seconds: 90,
    },
    writing: 'Write a short comparison table (two columns: advantages, downsides) for a decision you are facing, then turn it into a paragraph.',
    realLife: 'Use "The key difference is…" the next time you help someone choose between two things.',
    reviewIds: ['en-w04-l2-p3', 'en-w03-l4-p1', 'en-w09-l2-p3'],
    english: {
      examples: [
        { weak: 'This one good, that one also good, but different.', better: 'Both are good options. The key difference is the price.', note: 'Name the difference.' },
        { weak: 'It is more cheaper.', better: 'It is cheaper.', note: 'Short adjectives take -er, not "more".' },
        { weak: 'The bad thing is stuff.', better: 'The downside is the longer commute.', note: 'Precise downside.' },
      ],
      readAloud:
        'Both apartments are in good condition. / The advantage of the first one / is the location. / The downside / is the smaller kitchen. / Compared with the first, / the second is quieter. / The key difference / is the commute.',
      rewrite: {
        original: 'So the first house is, like, nice but far, and the second is, you know, near but small and stuff, so, um, both are okay but different, basically.',
        sample: 'The first house is spacious but far from the city. The second is closer but smaller. The key difference is space versus commute time.',
      },
    },
  },
  {
    ...META,
    id: 'en-w09-l5',
    week: 9,
    order: 45,
    level: 'upper-intermediate',
    topic: 'Opinions and discussion',
    title: 'Making a recommendation',
    objective: 'Recommend an option clearly, give your reasons and acknowledge conditions.',
    minutes: 13,
    prerequisites: ['en-w09-l4'],
    explanation:
      "A recommendation turns your comparison into advice. State your recommendation clearly, give one or two reasons, and mention any condition ('It depends on…'). 'On balance' shows you have weighed both sides. Recommendations sound more trustworthy when you admit a downside.",
    vocab: [
      {
        id: 'en-w09-l5-p1',
        target: "I'd recommend …",
        meaning: 'States your recommendation directly.',
        example: { target: "I'd recommend the two-bedroom flat for your family.", meaning: 'Recommending.' },
      },
      {
        id: 'en-w09-l5-p2',
        target: "If I were you, I'd …",
        meaning: 'Gives personal advice.',
        example: { target: "If I were you, I'd visit the area at night before deciding.", meaning: 'Personal advice.' },
      },
      {
        id: 'en-w09-l5-p3',
        target: 'On balance, …',
        meaning: 'Shows you considered both sides before concluding.',
        example: { target: 'On balance, the suburban house is better value.', meaning: 'Weighed conclusion.' },
      },
      {
        id: 'en-w09-l5-p4',
        target: 'It depends on …',
        meaning: 'Shows the answer changes with circumstances.',
        example: { target: 'It depends on how often you travel to the city.', meaning: 'Condition.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w09-l5-q1',
        prompt: 'Which recommendation is clearest and most trustworthy?',
        options: [
          'Buy this one, it is perfect, no problems at all!',
          "On balance, I'd recommend the first flat. It's smaller, but the location will save you time every day.",
          "Maybe this, maybe that, I don't know.",
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w09-l5-q2',
        prompt: 'Complete: "If I ___ you, I\'d ask for a second viewing."',
        answers: ['were', 'was'],
      },
      {
        kind: 'typed',
        id: 'en-w09-l5-q3',
        prompt: 'Complete: "On ___, the cheaper option makes more sense."',
        answers: ['balance'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w09-l5-q4',
        prompt: 'A friend asks: "Should I start a YouTube channel or focus on Facebook?" Write a recommendation with a condition.',
        modelAnswer: "It depends on your goal. If you want quick local reach, I'd recommend focusing on Facebook first. On balance, though, if you can post longer videos regularly, YouTube keeps your content searchable for years. If I were you, I'd start with one and add the other later.",
      },
    ],
    speaking: {
      prompt: 'A client asks you to recommend between two properties or two marketing options. Give a 90-second recommendation: your choice, two reasons, one downside, and a condition.',
      seconds: 90,
    },
    realLife: 'Next time someone asks for advice, use "On balance, I\'d recommend…" and mention one downside honestly.',
    reviewIds: ['en-w09-l4-p4', 'en-w09-l1-p3', 'en-w09-l3-p2'],
    english: {
      examples: [
        { weak: 'You should take this, trust me.', better: "I'd recommend this one because it fits your budget and your commute.", note: 'Recommendation + reasons.' },
        { weak: 'All are perfect.', better: "On balance, the second option is better, although it's slightly smaller.", note: 'Admit the downside.' },
        { weak: 'I don\'t know, up to you, whatever.', better: 'It depends on whether you need parking.', note: 'Name the deciding factor.' },
      ],
      readAloud:
        "On balance, / I'd recommend the garden flat. / It's a little further from the centre, / but it's quieter / and better value. / If I were you, / I'd visit it once more on a weekday evening.",
      rewrite: {
        original: 'So, um, I think, like, you can maybe take the first one, or the second one, both are, you know, okay, it depends, I guess, on stuff.',
        sample: "I'd recommend the first one, mainly because of the location. However, if you need more space, the second one is better.",
      },
    },
  },
];
