import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 6 — Summarising and explaining: short texts, videos, 60–90 s explanations, follow-up questions. */
export const EN_WEEK_06: Lesson[] = [
  {
    ...META,
    id: 'en-w06-l1',
    week: 6,
    order: 26,
    level: 'intermediate',
    topic: 'Summarising and explaining',
    title: 'Summarising a short text',
    objective: 'Summarise a short article in two or three sentences, main idea first.',
    minutes: 13,
    prerequisites: ['en-w05-l5'],
    explanation:
      "A good summary answers one question: what is this mostly about? Start with the main idea, add one or two key supporting points, and leave out examples and small details. Use your own words — a summary is not reading the text again. Read the practice text below, then summarise it.",
    vocab: [
      {
        id: 'en-w06-l1-p1',
        target: 'The main idea is that …',
        meaning: 'States the central message first.',
        example: { target: 'The main idea is that short videos build trust faster than photos.', meaning: 'Opening a summary.' },
      },
      {
        id: 'en-w06-l1-p2',
        target: 'According to the article, …',
        meaning: 'Reports what the text says (not your own opinion).',
        example: { target: 'According to the article, buyers want to see the neighbourhood, not only the home.', meaning: 'Reporting a source.' },
      },
      {
        id: 'en-w06-l1-p3',
        target: 'It explains how …',
        meaning: 'Describes what the text does.',
        example: { target: 'It explains how to light a small room for filming.', meaning: 'Describing content.' },
      },
      {
        id: 'en-w06-l1-p4',
        target: 'The key takeaway is …',
        meaning: 'States the most useful point for the listener.',
        example: { target: 'The key takeaway is to answer enquiries within the hour.', meaning: 'Closing a summary.' },
      },
    ],
    dialogue: [
      {
        speaker: 'Text',
        target:
          'Many people now begin their home search on social media rather than on property websites. They often watch short videos to get a feel for a neighbourhood before contacting an agent. Agents who post regular, honest videos about local cafés, parks and transport tend to receive warmer enquiries, because viewers feel they already know them. However, these videos work best when they are short and include clear contact details.',
        meaning: 'Practice text to summarise.',
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w06-l1-q1',
        prompt: 'What is the main idea of the practice text?',
        options: [
          'Cafés and parks are important in every city.',
          'Regular, honest neighbourhood videos help agents build trust with home-seekers on social media.',
          'Property websites are no longer used.',
        ],
        answerIndex: 1,
      },
      {
        kind: 'mcq',
        id: 'en-w06-l1-q2',
        prompt: 'Which detail is LEAST important for a short summary?',
        options: ['Videos should be short with contact details', 'Viewers feel they already know the agent', 'The specific examples: cafés, parks, transport'],
        answerIndex: 2,
        explanation: 'Specific examples are usually left out of a short summary.',
      },
      {
        kind: 'typed',
        id: 'en-w06-l1-q3',
        prompt: 'Complete: "The key ___ is to keep videos short and honest."',
        answers: ['takeaway', 'point', 'message', 'lesson'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w06-l1-q4',
        prompt: 'Summarise the practice text in two or three sentences in your own words.',
        modelAnswer: 'The main idea is that many home-seekers now start on social media, and agents who share honest neighbourhood videos build trust before the first contact. According to the article, the videos work best when they are short and include contact details.',
      },
    ],
    speaking: {
      prompt: 'Summarise the practice text aloud in 30–45 seconds without looking at it. Then summarise an article you read recently in the same way.',
      seconds: 60,
    },
    realLife: 'After reading a news item today, summarise it in two sentences to someone (or to yourself).',
    reviewIds: ['en-w05-l5-p3', 'en-w04-l4-p4'],
    english: {
      examples: [
        { weak: 'So the article says a lot of things, like, about videos and cafés and stuff.', better: 'The article argues that neighbourhood videos help agents earn trust.', note: 'Main idea, not a list.' },
        { weak: 'First it says… then it says… then it says…', better: 'The main idea is… The key takeaway is…', note: 'A summary is not a retelling.' },
        { weak: 'I think videos are the best thing ever.', better: 'According to the article, short videos work best.', note: 'Separate the source\'s view from your own.' },
      ],
      readAloud:
        'The main idea is simple. / Buyers want to understand a neighbourhood / before they contact an agent. / According to the article, / short, honest videos / help agents build that trust.',
      rewrite: {
        original: 'So basically the text is, like, about how people, you know, look at videos and stuff, on Facebook and things, before they, um, call the agent person.',
        sample: 'The text explains that many buyers watch social media videos about an area before they contact an agent.',
      },
    },
  },
  {
    ...META,
    id: 'en-w06-l2',
    week: 6,
    order: 27,
    level: 'intermediate',
    topic: 'Summarising and explaining',
    title: 'Summarising a video or podcast',
    objective: 'Describe what a video or podcast covers and what the speaker argues.',
    minutes: 12,
    prerequisites: ['en-w06-l1'],
    explanation:
      "Summarising spoken content is a useful skill for team meetings and for reacting to trends on your channel. Say what it is, what it covers, and the speaker's main point. 'In a nutshell' is a friendly way to give a one-sentence summary. Mention your own opinion only after the summary, and label it clearly.",
    vocab: [
      {
        id: 'en-w06-l2-p1',
        target: 'The video covers …',
        meaning: 'Says which topics the video includes.',
        example: { target: 'The video covers three ways to film small rooms.', meaning: 'Describing content.' },
      },
      {
        id: 'en-w06-l2-p2',
        target: 'The speaker argues that …',
        meaning: "Reports the speaker's main opinion.",
        example: { target: 'The speaker argues that authenticity matters more than expensive equipment.', meaning: 'Reporting an opinion.' },
      },
      {
        id: 'en-w06-l2-p3',
        target: "It's mainly about …",
        meaning: 'A simple, conversational summary opener.',
        example: { target: "It's mainly about building a personal brand as an agent.", meaning: 'Casual summary.' },
      },
      {
        id: 'en-w06-l2-p4',
        target: 'In a nutshell, …',
        meaning: 'Introduces a very short summary.',
        example: { target: 'In a nutshell, post less, but post better.', meaning: 'One-line summary.' },
        register: 'informal',
      },
      {
        id: 'en-w06-l2-p5',
        target: 'Personally, I think …',
        meaning: 'Clearly marks your own opinion after the summary.',
        example: { target: 'Personally, I think the advice works better for big channels.', meaning: 'Adding your view.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w06-l2-q1',
        prompt: 'What order works best for summarising a video?',
        options: ['Your opinion → random details', 'What it is → what it covers → main point → (your opinion)', 'Every detail in order'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w06-l2-q2',
        prompt: 'Complete: "In a ___, consistency beats perfection."',
        answers: ['nutshell'],
      },
      {
        kind: 'match',
        id: 'en-w06-l2-q3',
        prompt: 'Match each phrase to its purpose.',
        pairs: [
          { left: 'The video covers …', right: 'Topics included' },
          { left: 'The speaker argues that …', right: "Speaker's opinion" },
          { left: 'In a nutshell, …', right: 'One-sentence summary' },
          { left: 'Personally, I think …', right: 'Your own view' },
        ],
      },
      {
        kind: 'selfcheck',
        id: 'en-w06-l2-q4',
        prompt: 'Summarise a video you watched recently in three sentences using at least two phrases from this lesson.',
        modelAnswer: "It's a ten-minute video about growing a small Facebook page. It covers posting times, captions and replying to comments. In a nutshell, the speaker argues that replying to every comment early on builds a loyal audience.",
      },
    ],
    speaking: {
      prompt: 'Watch (or remember) a short video or podcast about marketing, property or any topic you like. Summarise it in 60 seconds, then add one sentence starting with "Personally, I think…".',
      seconds: 75,
    },
    realLife: 'Share a one-sentence "In a nutshell" summary of a useful video with a colleague or friend.',
    reviewIds: ['en-w06-l1-p1', 'en-w06-l1-p4', 'en-w04-l2-p3'],
    english: {
      examples: [
        { weak: 'The guy talks about, like, many things, it is good.', better: 'The speaker covers three editing tips for beginners.', note: 'Name what is covered.' },
        { weak: 'He says it is better, the authentic thing.', better: 'He argues that authentic content outperforms polished ads.', note: '"Argues that" + full idea.' },
        { weak: 'Basically, I mean, it is about, you know, branding.', better: 'In a nutshell, it is about building trust as an agent.', note: 'A clean one-liner.' },
      ],
      readAloud:
        'The video covers / three simple lighting tricks. / The speaker argues / that a cheap lamp and a window / are enough for most rooms. / In a nutshell, / use the light you already have.',
      rewrite: {
        original: 'I watched this video and, um, it was talking about, like, how to do the reels and stuff, the hooks and things, and he said, you know, to be fast, basically.',
        sample: 'I watched a video about writing reel hooks. The speaker argues that the first two seconds decide whether people keep watching.',
      },
    },
  },
  {
    ...META,
    id: 'en-w06-l3',
    week: 6,
    order: 28,
    level: 'intermediate',
    topic: 'Summarising and explaining',
    title: 'The 60–90 second explanation',
    objective: 'Explain how something works in 60–90 seconds using point → steps/details → example → wrap-up.',
    minutes: 14,
    prerequisites: ['en-w06-l2'],
    explanation:
      "When you explain something, start with a one-sentence overview, give the main steps or details, add one concrete example, and finish with a short wrap-up. This shape prevents rambling because you always know where you are. Pause between sections — those pauses help the listener absorb the information.",
    vocab: [
      {
        id: 'en-w06-l3-p1',
        target: 'Let me explain how … works.',
        meaning: 'Announces an explanation.',
        example: { target: 'Let me explain how our lead form works.', meaning: 'Starting an explanation.' },
      },
      {
        id: 'en-w06-l3-p2',
        target: "Here's the basic idea: …",
        meaning: 'Gives a one-sentence overview before the details.',
        example: { target: "Here's the basic idea: every enquiry goes straight to an agent's phone.", meaning: 'Overview.' },
      },
      {
        id: 'en-w06-l3-p3',
        target: 'For example, …',
        meaning: 'Introduces one concrete example.',
        example: { target: 'For example, if someone asks at 9 p.m., the agent sees it immediately.', meaning: 'Example.' },
      },
      {
        id: 'en-w06-l3-p4',
        target: 'So, to sum up, …',
        meaning: 'Brings the explanation to a close.',
        example: { target: 'So, to sum up, no enquiry waits until the next morning.', meaning: 'Wrap-up.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w06-l3-q1',
        prompt: 'What comes first in a clear explanation?',
        options: ['Every technical detail', 'A one-sentence overview', 'An apology'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w06-l3-q2',
        prompt: 'Complete: "So, to sum ___, the system saves everyone time."',
        answers: ['up'],
      },
      {
        kind: 'match',
        id: 'en-w06-l3-q3',
        prompt: 'Match each phrase to its section.',
        pairs: [
          { left: "Here's the basic idea: …", right: 'Overview' },
          { left: 'First … then …', right: 'Steps' },
          { left: 'For example, …', right: 'Example' },
          { left: 'So, to sum up, …', right: 'Wrap-up' },
        ],
      },
      {
        kind: 'selfcheck',
        id: 'en-w06-l3-q4',
        prompt: 'Write a short explanation of how you plan a social media post, using the four-part shape.',
        modelAnswer: "Here's the basic idea: every post starts with one clear message. First, I choose the message. Then I pick a photo or clip that shows it, and finally I write a short caption with a question. For example, for a garden flat, the message might be 'outdoor space in the city'. So, to sum up, one message drives every choice.",
      },
    ],
    speaking: {
      prompt: 'Explain how something works in 60–90 seconds: a tool you use, a recipe, how a property viewing works, or how you edit a video. Use the four-part shape and pause between parts.',
      seconds: 90,
    },
    writing: 'Write the outline (four bullet points) for an explanation you could give on your channel.',
    realLife: 'Next time someone asks how something works, start with "Here\'s the basic idea…".',
    reviewIds: ['en-w06-l2-p4', 'en-w04-l4-p1', 'en-w02-l5-p4'],
    english: {
      examples: [
        { weak: 'Okay so there are buttons and you click and then a lot of things happen and it goes.', better: "Here's the basic idea: you fill in one short form, and an agent calls you back.", note: 'Overview first.' },
        { weak: 'It is like, for example, many things, for example.', better: 'For example, a buyer in another city can book a video tour.', note: 'One concrete example.' },
        { weak: 'And yeah, that is how it is, I think.', better: 'So, to sum up, buyers get answers faster.', note: 'A confident wrap-up.' },
      ],
      readAloud:
        "Let me explain how a virtual viewing works. / Here's the basic idea: / the agent walks through the home on a video call. / For example, / a buyer abroad can ask to see the view from the balcony. / So, to sum up, / distance is no longer a problem.",
      rewrite: {
        original: 'So the booking, basically, you go to the page and, like, there is a calendar thing and stuff and you choose and then, um, you get an email, I think, and then it is booked, yeah.',
        sample: 'To book a viewing, choose a time on the calendar page. You will get a confirmation email, and the booking is complete.',
      },
    },
  },
  {
    ...META,
    id: 'en-w06-l4',
    week: 6,
    order: 29,
    level: 'intermediate',
    topic: 'Summarising and explaining',
    title: 'Asking good follow-up questions',
    objective: 'Keep conversations going and show interest with open follow-up questions.',
    minutes: 12,
    prerequisites: ['en-w06-l3'],
    explanation:
      "Follow-up questions show you are listening and take pressure off you as a speaker — the other person talks, and you have time to think. Open questions (how, what, why) invite longer answers than yes/no questions. Base your question on something the person just said.",
    vocab: [
      {
        id: 'en-w06-l4-p1',
        target: 'What happened next?',
        meaning: 'Invites the person to continue a story.',
        example: { target: 'Wow, the power went out during the event? What happened next?', meaning: 'Continuing a story.' },
      },
      {
        id: 'en-w06-l4-p2',
        target: 'What made you decide to …?',
        meaning: "Asks about someone's reasons politely.",
        example: { target: 'What made you decide to start your own channel?', meaning: 'Asking about reasons.' },
      },
      {
        id: 'en-w06-l4-p3',
        target: 'Could you tell me more about …?',
        meaning: 'Asks for more detail, politely.',
        example: { target: 'Could you tell me more about the budget?', meaning: 'Asking for detail.' },
      },
      {
        id: 'en-w06-l4-p4',
        target: 'What was the hardest part?',
        meaning: 'Invites reflection and a more personal answer.',
        example: { target: 'Moving to a new city sounds exciting. What was the hardest part?', meaning: 'Deepening the conversation.' },
      },
      {
        id: 'en-w06-l4-p5',
        target: 'How did you …?',
        meaning: 'Asks about method or process.',
        example: { target: 'How did you find your first clients?', meaning: 'Asking about process.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w06-l4-q1',
        prompt: 'Which question invites the longest answer?',
        options: ['Did you like it?', 'Was it hard?', 'What was the hardest part?'],
        answerIndex: 2,
      },
      {
        kind: 'typed',
        id: 'en-w06-l4-q2',
        prompt: 'Complete: "What ___ you decide to work in real estate?"',
        answers: ['made'],
      },
      {
        kind: 'mcq',
        id: 'en-w06-l4-q3',
        prompt: 'A colleague says, "We finally launched the new website." Which follow-up is best?',
        options: ['Okay.', 'Congratulations! How did the team handle the last-minute changes?', 'I also have a website.'],
        answerIndex: 1,
      },
      {
        kind: 'selfcheck',
        id: 'en-w06-l4-q4',
        prompt: 'A friend says: "I just got back from a trip to Turkey." Write three different follow-up questions.',
        modelAnswer: 'What made you decide to go to Turkey? What was the best part of the trip? Could you tell me more about the places you visited?',
      },
    ],
    speaking: {
      prompt: 'Imagine a client says: "We are thinking of moving to this city next year." Ask four follow-up questions aloud, pausing as if listening to each answer. Then say how you would summarise what they told you.',
      seconds: 60,
    },
    realLife: 'In one conversation today, ask at least two follow-up questions before sharing your own story.',
    reviewIds: ['en-w06-l3-p2', 'en-w02-l3-p4'],
    english: {
      examples: [
        { weak: 'Cool.', better: 'That sounds exciting. What happened next?', note: 'React, then invite more.' },
        { weak: 'Why you did that?', better: 'What made you decide to do that?', note: 'Correct word order and a softer tone.' },
        { weak: 'And the money, the budget, how much, like?', better: 'Could you tell me more about the budget?', note: 'Polite and clear.' },
      ],
      readAloud:
        "That's a big change. / What made you decide to move? / And how did you find the new apartment? / Could you tell me more / about the area you chose?",
      rewrite: {
        original: 'So, um, the thing you said, the, like, the moving thing, how was it and stuff, you know?',
        sample: 'You mentioned you moved recently. How did it go?',
      },
    },
  },
  {
    ...META,
    id: 'en-w06-l5',
    week: 6,
    order: 30,
    level: 'intermediate',
    topic: 'Summarising and explaining',
    title: 'Explaining a process and handling questions',
    objective: 'Explain a multi-step process clearly and answer follow-up questions calmly.',
    minutes: 14,
    prerequisites: ['en-w06-l4'],
    explanation:
      "This review lesson combines explaining and questioning. When you explain a process, say how many stages there are, use 'once' and 'before' to link them, and mention how long it takes if you know. When someone asks a follow-up question, it is fine to pause, repeat the key word of the question, and then answer.",
    vocab: [
      {
        id: 'en-w06-l5-p1',
        target: 'The process has … stages.',
        meaning: 'Gives the listener a map before the details.',
        example: { target: 'The process has three stages: viewing, offer and contract.', meaning: 'Overview of a process.' },
      },
      {
        id: 'en-w06-l5-p2',
        target: 'Once …, …',
        meaning: 'Shows that one step must finish before the next begins.',
        example: { target: 'Once the offer is accepted, we prepare the contract.', meaning: 'Linking stages.' },
      },
      {
        id: 'en-w06-l5-p3',
        target: 'Before …, make sure …',
        meaning: 'Gives an important condition or warning.',
        example: { target: 'Before you sign, make sure you have read every page.', meaning: 'Giving advice in a process.' },
      },
      {
        id: 'en-w06-l5-p4',
        target: 'The whole process usually takes …',
        meaning: 'Sets a time expectation (use "usually" if it varies).',
        example: { target: 'The whole process usually takes four to six weeks.', meaning: 'Duration.' },
      },
    ],
    practice: [
      {
        kind: 'typed',
        id: 'en-w06-l5-q1',
        prompt: 'Complete: "___ the payment is received, we send the keys." (as soon as / after)',
        answers: ['Once', 'When', 'After', 'As soon as'],
      },
      {
        kind: 'mcq',
        id: 'en-w06-l5-q2',
        prompt: 'A client asks a question you need a second to think about. Which is the calmest response?',
        options: ["'Um, um, um…'", "'The deposit? (pause) The deposit is paid when you sign the contract.'", "'I don't know, ask someone else.'"],
        answerIndex: 1,
        explanation: 'Repeating the key word gives you a moment and shows you understood.',
      },
      {
        kind: 'selfcheck',
        id: 'en-w06-l5-q3',
        prompt: 'Explain a process you know (renting a flat, publishing a video, applying for a job) in five sentences using: The process has… / Once… / Before… / The whole process usually takes…',
        modelAnswer: 'Publishing a video on our page has three stages. First, I film and edit the clip. Once it is edited, my manager reviews it. Before we post, we make sure the captions are correct. The whole process usually takes two days.',
      },
    ],
    roleplay: [
      {
        id: 'en-w06-l5-n1',
        speaker: 'First-time renter',
        target: "I've never rented an apartment before. How does it work?",
        meaning: 'A client asks for an explanation.',
        choices: [
          {
            text: 'No problem. The process has three stages: choosing a flat, applying, and signing the lease.',
            meaning: 'Gives an overview first.',
            next: 'en-w06-l5-n2',
            ok: true,
            feedback: 'The map makes everything that follows easier to understand.',
          },
          {
            text: 'Oh, there is a lot of stuff, papers and things, and, like, money and stuff, it is complicated.',
            meaning: 'Vague and worrying.',
            next: 'en-w06-l5-n2',
            ok: false,
            feedback: 'Give a simple overview with the number of stages.',
          },
        ],
      },
      {
        id: 'en-w06-l5-n2',
        speaker: 'First-time renter',
        target: 'What happens when I apply?',
        meaning: 'A follow-up question.',
        choices: [
          {
            text: 'You send a short form and a copy of your ID. Once the landlord approves it, we arrange the lease.',
            meaning: 'Clear steps linked with "once".',
            next: 'en-w06-l5-n3',
            ok: true,
            feedback: 'Precise and well-linked.',
          },
          {
            text: 'Then you apply and then it is applied and then, yeah.',
            meaning: 'Circular.',
            next: 'en-w06-l5-n3',
            ok: false,
            feedback: 'Describe what the person actually does at this stage.',
          },
        ],
      },
      {
        id: 'en-w06-l5-n3',
        speaker: 'First-time renter',
        target: 'Is there anything I should be careful about?',
        meaning: 'Asks for advice.',
        choices: [
          {
            text: 'Good question. Before you sign, make sure you understand the notice period and what the deposit covers.',
            meaning: 'Calm acknowledgement, specific advice.',
            next: 'en-w06-l5-n4',
            ok: true,
            feedback: 'Helpful, specific and honest.',
          },
          {
            text: 'No, nothing, just sign quickly.',
            meaning: 'Rushes the client.',
            next: 'en-w06-l5-n4',
            ok: false,
            feedback: 'Encourage the client to read carefully. Trust matters more than speed.',
          },
        ],
      },
      {
        id: 'en-w06-l5-n4',
        speaker: 'First-time renter',
        target: 'How long does it all take?',
        meaning: 'Asks about time.',
        choices: [
          {
            text: 'It depends on the landlord, but the whole process usually takes one to two weeks. I will keep you updated at each stage.',
            meaning: 'Honest estimate plus reassurance.',
            next: null,
            ok: true,
            feedback: 'An honest range is better than a promise you cannot keep.',
          },
          {
            text: 'One day, guaranteed!',
            meaning: 'Unrealistic promise.',
            next: null,
            ok: false,
            feedback: 'Avoid promises you cannot control. Give a realistic range.',
          },
        ],
      },
    ],
    speaking: {
      prompt: 'Explain a process from your work or life for 90 seconds. Then ask yourself two follow-up questions aloud and answer them calmly.',
      seconds: 90,
    },
    realLife: 'Write a short step-by-step explanation of one task you often explain to others. Keep it for future use.',
    reviewIds: ['en-w06-l3-p4', 'en-w06-l4-p3', 'en-w05-l3-p2', 'en-w02-l5-p3'],
    english: {
      examples: [
        { weak: 'There are many steps and it is long.', better: 'The process has four stages and usually takes a month.', note: 'Number of stages + time.' },
        { weak: 'After you do that then after that the next.', better: 'Once the form is approved, we book the inspection.', note: '"Once" links stages neatly.' },
        { weak: 'Be careful of stuff.', better: 'Before you transfer money, make sure the account details are confirmed by phone.', note: 'Name the exact risk.' },
      ],
      readAloud:
        'The process has three stages. / First, you choose a property. / Once your offer is accepted, / we prepare the contract. / Before you sign, / make sure you read it carefully. / The whole process / usually takes about a month.',
      rewrite: {
        original: 'So you, like, choose a house and then there is papers and the bank and stuff, and then, basically, after some time, you get it, I think, yeah.',
        sample: 'First, you choose a house. Then the bank approves your loan, and you sign the papers. After that, you receive the keys.',
      },
    },
  },
];
