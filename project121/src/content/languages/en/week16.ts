import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 16 — Consolidation: clarity toolkit, precision and linking, stories, work conversations, persuasion and recovery. */
export const EN_WEEK_16: Lesson[] = [
  {
    ...META,
    id: 'en-w16-l1',
    week: 16,
    order: 76,
    level: 'upper-intermediate',
    topic: 'Consolidation',
    title: 'Review: the clarity toolkit',
    objective: 'Combine short sentences, comfortable pauses and finished thoughts in a longer answer.',
    minutes: 13,
    prerequisites: ['en-w15-l5'],
    explanation:
      "This week brings everything together. Today's focus is the foundation from weeks 1–2: one idea per sentence, a calm pause instead of a filler, and a clear ending. These habits matter even more in longer answers. Notice how far you have come — and keep being patient with yourself on harder days.",
    vocab: [
      {
        id: 'en-w16-l1-p1',
        target: 'To put it simply, …',
        meaning: 'Restates a complex idea in plain words.',
        example: { target: 'To put it simply, we need fewer posts and better videos.', meaning: 'Simplifying.' },
      },
      {
        id: 'en-w16-l1-p2',
        target: 'My key message is …',
        meaning: 'States the one thing you want people to remember.',
        example: { target: 'My key message is that speed builds trust.', meaning: 'Core message.' },
      },
      {
        id: 'en-w16-l1-p3',
        target: "I'll keep this brief.",
        meaning: 'Promises a short contribution — and helps you keep it short.',
        example: { target: "I'll keep this brief: the launch is on track.", meaning: 'Brevity.' },
      },
      {
        id: 'en-w16-l1-p4',
        target: 'Let me pause there.',
        meaning: 'Ends your turn and invites reaction.',
        example: { target: "That's the plan so far. Let me pause there for questions.", meaning: 'Handing over.' },
      },
    ],
    practice: [
      {
        kind: 'selfcheck',
        id: 'en-w16-l1-q1',
        prompt: "Rewrite with short sentences, no fillers and a clear ending: 'So, like, the open house was, you know, busy and stuff and people liked the kitchen and the, um, garden, basically, and I think, maybe, two families want to come back, so yeah.'",
        modelAnswer: 'The open house was busy. Visitors especially liked the kitchen and the garden. Two families want a second viewing. That\'s the update.',
      },
      {
        kind: 'mcq',
        id: 'en-w16-l1-q2',
        prompt: 'Which habit from week 1 helps most when you need thinking time?',
        options: ['Speaking faster', 'A comfortable pause', "Repeating 'you know'"],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w16-l1-q3',
        prompt: 'Complete: "To put it ___, the client wants more video."',
        answers: ['simply', 'plainly'],
      },
      {
        kind: 'match',
        id: 'en-w16-l1-q4',
        prompt: 'Match each clarity habit to a phrase that supports it.',
        pairs: [
          { left: 'One main message', right: 'My key message is …' },
          { left: 'Keeping it short', right: "I'll keep this brief." },
          { left: 'Plain words', right: 'To put it simply, …' },
          { left: 'Clear ending', right: 'Let me pause there.' },
        ],
      },
    ],
    speaking: {
      prompt: 'Talk for two minutes about how your work or daily routine has changed in the last few months. Focus only on the basics: one idea per sentence, pauses instead of fillers, and a clear final sentence.',
      seconds: 120,
    },
    realLife: 'In one conversation today, consciously use the week-1 habits: short sentences, one calm pause, a finished ending.',
    reviewIds: ['en-w01-l2-p1', 'en-w01-l3-p1', 'en-w01-l4-p2', 'en-w02-l1-p2'],
    english: {
      examples: [
        { weak: 'And so, basically, the thing is that we, like, need to, you know…', better: 'To put it simply, we need more time.', note: 'Plain words, one idea.' },
        { weak: '(a three-minute answer with no main point)', better: 'My key message is that the plan works. Here is why.', note: 'Lead with the message.' },
        { weak: '…and yeah, so, I don\'t know, that\'s it, more or less.', better: 'Let me pause there.', note: 'A clean handover.' },
      ],
      readAloud:
        "I'll keep this brief. / The campaign is on track. / Enquiries are steady. / One video is late, / but it will be ready on Friday. / To put it simply, / we're in a good position. / Let me pause there.",
      rewrite: {
        original: 'Okay so, um, basically, I wanted to say, like, a quick thing, about, you know, the campaign, it is going, I think, okay, mostly, and stuff, so, yeah.',
        sample: "I'll keep this brief: the campaign is going well overall.",
      },
      selfReview: ['Compared with week 1, are my sentences shorter and more finished?', 'Do I pause more comfortably now?'],
    },
  },
  {
    ...META,
    id: 'en-w16-l2',
    week: 16,
    order: 77,
    level: 'upper-intermediate',
    topic: 'Consolidation',
    title: 'Review: precise words and smooth links',
    objective: 'Use precise vocabulary and natural linkers together in a two-minute explanation.',
    minutes: 13,
    prerequisites: ['en-w16-l1'],
    explanation:
      "Weeks 3–4 gave you precise nouns, adjectives and verbs, and natural linking words. Today you combine them. Precise words make each sentence clear; linkers show how sentences connect. Remember: one strong word beats two weak ones, and one linker per connection is enough.",
    vocab: [
      {
        id: 'en-w16-l2-p1',
        target: 'More specifically, …',
        meaning: 'Narrows a general statement to a precise detail.',
        example: { target: 'The ad underperformed. More specifically, the click rate dropped after day three.', meaning: 'Narrowing down.' },
      },
      {
        id: 'en-w16-l2-p2',
        target: 'In particular, …',
        meaning: 'Highlights one item from a group.',
        example: { target: 'Buyers liked the outdoor areas — in particular, the rooftop terrace.', meaning: 'Highlighting.' },
      },
      {
        id: 'en-w16-l2-p3',
        target: 'Not only …, but also …',
        meaning: 'Emphasises two advantages together.',
        example: { target: 'The new format is not only cheaper, but also faster to produce.', meaning: 'Double emphasis.' },
      },
      {
        id: 'en-w16-l2-p4',
        target: 'To be precise, …',
        meaning: 'Corrects or sharpens a general statement.',
        example: { target: 'We had lots of visitors — to be precise, thirty-four.', meaning: 'Sharpening.' },
      },
    ],
    practice: [
      {
        kind: 'selfcheck',
        id: 'en-w16-l2-q1',
        prompt: "Improve with precise words and one or two linkers: 'The thing was good and nice, and people liked stuff a lot, and also it was very cheap, and also fast.'",
        modelAnswer: 'The campaign was effective. Viewers responded well to the resident interviews in particular. Not only was it affordable, but it was also quick to produce.',
      },
      {
        kind: 'match',
        id: 'en-w16-l2-q2',
        prompt: 'Replace each weak word with a precise one.',
        pairs: [
          { left: 'very big', right: 'huge' },
          { left: 'good (ad that worked)', right: 'effective' },
          { left: 'get (more buyers)', right: 'attract' },
          { left: 'thing (a problem)', right: 'issue' },
        ],
      },
      {
        kind: 'typed',
        id: 'en-w16-l2-q3',
        prompt: 'Complete: "It is not only cheaper, ___ also faster."',
        answers: ['but'],
      },
      {
        kind: 'mcq',
        id: 'en-w16-l2-q4',
        prompt: 'Which paragraph uses linkers naturally?',
        options: [
          'Moreover, however, therefore, the results improved.',
          'The views rose. However, enquiries stayed flat, so we changed the call to action.',
          'And so and then also therefore it was okay.',
        ],
        answerIndex: 1,
      },
    ],
    speaking: {
      prompt: 'Explain a recent result or decision at work (or in your life) for two minutes. Use at least four precise words, one contrast linker, one result linker and "More specifically" or "In particular".',
      seconds: 120,
    },
    realLife: 'Review a recent report or long message. Replace two vague words and remove one unnecessary linker.',
    reviewIds: ['en-w03-l2-p1', 'en-w03-l3-p1', 'en-w04-l2-p1', 'en-w04-l3-p1'],
    english: {
      examples: [
        { weak: 'Lots of people came, a lot, many.', better: 'Plenty of people came — to be precise, forty-two.', note: 'Precise when you know the number.' },
        { weak: 'They liked everything, like the stuff outside.', better: 'They liked the outdoor areas, in particular the terrace.', note: 'Highlight one item.' },
        { weak: 'It is cheap and also it is fast and also good.', better: 'It is not only affordable, but also fast to produce.', note: 'Combine two strengths elegantly.' },
      ],
      readAloud:
        "The campaign was effective. / More specifically, / the resident videos attracted serious buyers. / In particular, / the market episode performed well. / However, / the photo ads were less successful, / so we're shifting the budget to video.",
      rewrite: {
        original: 'The results were, like, good, very good, and people did a lot of stuff, clicks and things, and, um, but the other things were not so good, so, basically, we change stuff.',
        sample: 'The video ads were effective and generated many clicks. However, the photo ads underperformed, so we are moving the budget to video.',
      },
    },
  },
  {
    ...META,
    id: 'en-w16-l3',
    week: 16,
    order: 78,
    level: 'upper-intermediate',
    topic: 'Consolidation',
    title: 'Review: stories and explanations',
    objective: 'Tell a story and explain a process, each in about 90 seconds, with clear structure.',
    minutes: 14,
    prerequisites: ['en-w16-l2'],
    explanation:
      "Weeks 5–6 gave you the four-part story and the point → details → example → wrap-up explanation. Today you practise both again, adding a few phrases that help with longer stories. 'To cut a long story short' is especially useful when you notice you are giving too much background — it lets you jump to the important part.",
    vocab: [
      {
        id: 'en-w16-l3-p1',
        target: 'This reminds me of a time when …',
        meaning: 'Links a conversation topic to your story.',
        example: { target: 'This reminds me of a time when a client asked for a tour at midnight.', meaning: 'Story bridge.' },
      },
      {
        id: 'en-w16-l3-p2',
        target: 'To cut a long story short, …',
        meaning: 'Skips extra detail and jumps to the main point.',
        example: { target: 'To cut a long story short, we found the keys and the viewing went ahead.', meaning: 'Shortening a story.' },
        register: 'informal',
      },
      {
        id: 'en-w16-l3-p3',
        target: 'The turning point was …',
        meaning: 'Highlights the moment things changed.',
        example: { target: 'The turning point was when we started filming residents.', meaning: 'Key moment.' },
      },
      {
        id: 'en-w16-l3-p4',
        target: 'In practical terms, …',
        meaning: 'Explains what something means for real life.',
        example: { target: 'In practical terms, you can move in on the first of the month.', meaning: 'Practical meaning.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w16-l3-q1',
        prompt: 'You notice your story has too much background. Which phrase helps?',
        options: ['To cut a long story short, …', 'And also, another detail …', 'Let me start again from the beginning …'],
        answerIndex: 0,
      },
      {
        kind: 'typed',
        id: 'en-w16-l3-q2',
        prompt: 'Complete: "The turning ___ was the first video we posted."',
        answers: ['point', 'moment'],
      },
      {
        kind: 'typed',
        id: 'en-w16-l3-q3',
        prompt: 'Complete: "In practical ___, this means lower monthly costs."',
        answers: ['terms'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w16-l3-q4',
        prompt: 'Write a five-sentence story with a turning point and a lesson, using two phrases from this lesson.',
        modelAnswer: 'This reminds me of a time when our channel had almost no viewers. We tried everything: new music, new thumbnails, more posts. The turning point was when a viewer asked us to show the neighbourhood, not just the flats. To cut a long story short, those neighbourhood videos became our most popular series. What I learned was to listen to the audience first.',
      },
    ],
    speaking: {
      prompt: 'Part 1 (about 60 seconds): tell a story with a turning point. Part 2 (about 60 seconds): explain how something works using overview → steps → example → "In practical terms…".',
      seconds: 120,
    },
    realLife: 'Share a short story at your next social or work occasion. Use "To cut a long story short" if you notice it getting long.',
    reviewIds: ['en-w05-l1-p2', 'en-w05-l4-p2', 'en-w06-l3-p2', 'en-w06-l5-p1'],
    english: {
      examples: [
        { weak: '…and then my cousin, and his car, and the weather, and the road, and…', better: 'To cut a long story short, we arrived just in time.', note: 'Skip to what matters.' },
        { weak: 'Something happened and it changed.', better: 'The turning point was the client\'s phone call.', note: 'Name the moment of change.' },
        { weak: 'So technically, basically, the system works, like, in a way.', better: 'In practical terms, you get a reply within an hour.', note: 'Connect to real life.' },
      ],
      readAloud:
        "This reminds me of a time / when a buyer flew in for one day only. / The turning point was / a last-minute video call with her family. / To cut a long story short, / she made an offer that evening.",
      rewrite: {
        original: 'So there was this time, um, long story, so, the client, and her husband, and they had, like, a dog, and the flat, and stuff happened, and, you know, they bought it at the end.',
        sample: 'Once, a couple almost walked away because the flat did not allow dogs. The turning point was when the landlord agreed to a pet clause. To cut a long story short, they signed the next day.',
      },
    },
  },
  {
    ...META,
    id: 'en-w16-l4',
    week: 16,
    order: 79,
    level: 'upper-intermediate',
    topic: 'Consolidation',
    title: 'Review: a complete client conversation',
    objective: 'Handle a full client conversation: listen, clarify, recommend, agree and follow up.',
    minutes: 15,
    prerequisites: ['en-w16-l3'],
    explanation:
      "This lesson combines weeks 7–10: answering questions, listening, clarifying, recommending and confirming. In real conversations these skills come in quick succession. Focus on the flow: understand first, then advise, then agree on a next step. Calm pauses between steps are perfectly normal.",
    vocab: [
      {
        id: 'en-w16-l4-p1',
        target: "Just to recap what you've told me, …",
        meaning: "Summarises the client's needs before advising.",
        example: { target: "Just to recap what you've told me, you need two bedrooms near the metro.", meaning: 'Recap of needs.' },
      },
      {
        id: 'en-w16-l4-p2',
        target: "Here's what I suggest.",
        meaning: 'Introduces your recommendation.',
        example: { target: "Here's what I suggest: we view two flats on Saturday.", meaning: 'Recommendation.' },
      },
      {
        id: 'en-w16-l4-p3',
        target: 'Shall I go ahead and …?',
        meaning: 'Asks permission to take the next step.',
        example: { target: 'Shall I go ahead and book the viewings?', meaning: 'Next step.' },
      },
      {
        id: 'en-w16-l4-p4',
        target: "I'll keep you posted.",
        meaning: 'Promises updates.',
        example: { target: "I'll keep you posted as soon as the landlord replies.", meaning: 'Follow-up promise.' },
      },
    ],
    practice: [
      {
        kind: 'match',
        id: 'en-w16-l4-q1',
        prompt: 'Put the conversation in order by matching steps to phrases.',
        pairs: [
          { left: '1. Understand', right: 'What matters most to you?' },
          { left: '2. Recap', right: "Just to recap what you've told me, …" },
          { left: '3. Recommend', right: "Here's what I suggest." },
          { left: '4. Next step', right: 'Shall I go ahead and …?' },
        ],
      },
      {
        kind: 'typed',
        id: 'en-w16-l4-q2',
        prompt: 'Complete: "I\'ll keep you ___."',
        answers: ['posted', 'updated', 'informed'],
      },
      {
        kind: 'typed',
        id: 'en-w16-l4-q3',
        prompt: 'Complete: "Shall I go ___ and send the contract?"',
        answers: ['ahead'],
      },
    ],
    roleplay: [
      {
        id: 'en-w16-l4-n1',
        speaker: 'Client',
        target: "Hi. We're relocating for work and need somewhere to rent quickly. We have a toddler.",
        meaning: 'A client describes their situation.',
        choices: [
          {
            text: 'Welcome, and congratulations on the new job. What matters most to you in the new home?',
            meaning: 'Warm opening and an open question.',
            next: 'en-w16-l4-n2',
            ok: true,
            feedback: 'You started by understanding, not selling.',
          },
          {
            text: 'Great! I have fifty flats. Let me show you all of them.',
            meaning: 'Sells before listening.',
            next: 'en-w16-l4-n2',
            ok: false,
            feedback: 'Ask about their needs first.',
          },
        ],
      },
      {
        id: 'en-w16-l4-n2',
        speaker: 'Client',
        target: "Safety, a park nearby, and not too far from the office. And something 'reasonable'.",
        meaning: 'Needs with one vague word.',
        choices: [
          {
            text: "That makes sense. When you say 'reasonable', do you have a monthly range in mind?",
            meaning: 'Listening signal and clarification.',
            next: 'en-w16-l4-n3',
            ok: true,
            feedback: 'You clarified the vague word — essential for a good recommendation.',
          },
          {
            text: 'Okay, cheap, got it.',
            meaning: 'Assumes meaning.',
            next: 'en-w16-l4-n3',
            ok: false,
            feedback: "'Reasonable' may not mean 'cheap'. Ask a clarification question.",
          },
        ],
      },
      {
        id: 'en-w16-l4-n3',
        speaker: 'Client',
        target: 'Ideally under 2,000 a month.',
        meaning: 'The client gives a budget.',
        choices: [
          {
            text: "Just to recap what you've told me: a safe area, a park nearby, a short commute, under 2,000. Here's what I suggest: two flats in Green Hill — both near a playground.",
            meaning: 'Recap then recommendation.',
            next: 'en-w16-l4-n4',
            ok: true,
            feedback: 'Clear recap and a focused recommendation.',
          },
          {
            text: 'So, um, there are things, flats, some places, maybe, we will see.',
            meaning: 'Vague.',
            next: 'en-w16-l4-n4',
            ok: false,
            feedback: 'Summarise their needs and make a specific suggestion.',
          },
        ],
      },
      {
        id: 'en-w16-l4-n4',
        speaker: 'Client',
        target: 'Green Hill sounds good. What now?',
        meaning: 'The client is ready for the next step.',
        choices: [
          {
            text: "Shall I go ahead and book viewings for Saturday morning? I'll send you the details today and keep you posted.",
            meaning: 'Proposes next step and follow-up.',
            next: null,
            ok: true,
            feedback: 'A confident, complete close.',
          },
          {
            text: 'Now? Um, I don\'t know, call me maybe.',
            meaning: 'No clear next step.',
            next: null,
            ok: false,
            feedback: 'Always propose a specific next step.',
          },
        ],
      },
    ],
    speaking: {
      prompt: 'Act out a full client conversation (both sides) for about two minutes: open question, listening signal, clarification, recap, recommendation, next step.',
      seconds: 120,
    },
    realLife: 'In your next client or colleague conversation, finish with "Shall I go ahead and…?" or "I\'ll keep you posted."',
    reviewIds: ['en-w10-l5-p1', 'en-w10-l3-p4', 'en-w09-l5-p1', 'en-w07-l4-p1'],
    english: {
      examples: [
        { weak: 'So, okay, you want things, I will find things.', better: "Just to recap what you've told me: two bedrooms, near a park, under 2,000.", note: 'Recap shows you listened.' },
        { weak: 'Maybe you can look at some flats, if you want, or not.', better: "Here's what I suggest: two viewings on Saturday.", note: 'Confident recommendation.' },
        { weak: 'Okay, bye, call me.', better: "Shall I go ahead and book them? I'll keep you posted.", note: 'Clear next step.' },
      ],
      readAloud:
        "Just to recap what you've told me: / a quiet street, / two bedrooms, / and a short commute. / Here's what I suggest: / two viewings this Saturday. / Shall I go ahead and book them? / I'll keep you posted.",
      rewrite: {
        original: 'So, like, you want, um, the house with the things you said, and, you know, I will maybe find some and, um, tell you, or something, okay?',
        sample: "Just to recap: you want a house with a garden near a school. Here's what I suggest — I'll shortlist three options and send them to you tomorrow.",
      },
    },
  },
  {
    ...META,
    id: 'en-w16-l5',
    week: 16,
    order: 80,
    level: 'upper-intermediate',
    topic: 'Consolidation',
    title: 'Review: persuasion, register and recovery',
    objective: 'Persuade ethically, adjust register and recover calmly — all in one task.',
    minutes: 14,
    prerequisites: ['en-w16-l4'],
    explanation:
      "The last review lesson combines weeks 11–15: honest persuasion, choosing the right register, and recovering when words go missing. In real life these happen together — you might pitch an idea formally, switch to a casual tone, and lose a word along the way. Today's task practises that mix. Calm and clear always beats fast and perfect.",
    vocab: [
      {
        id: 'en-w16-l5-p1',
        target: "I'd strongly encourage …",
        meaning: 'A firm but respectful recommendation.',
        example: { target: "I'd strongly encourage you to visit the area at different times of day.", meaning: 'Strong recommendation.' },
      },
      {
        id: 'en-w16-l5-p2',
        target: 'With respect, …',
        meaning: 'A formal softener before disagreeing.',
        example: { target: "With respect, I think the timeline is too tight for quality work.", meaning: 'Formal disagreement.' },
        register: 'formal',
      },
      {
        id: 'en-w16-l5-p3',
        target: 'Let me rephrase that.',
        meaning: 'A recovery phrase to say something more clearly.',
        example: { target: "That came out wrong — let me rephrase that. I mean we need one more week.", meaning: 'Recovery.' },
      },
      {
        id: 'en-w16-l5-p4',
        target: 'To put it more formally, …',
        meaning: 'Switches register up for emails or senior audiences.',
        example: { target: "We're running late — to put it more formally, the delivery date will need to be revised.", meaning: 'Register shift.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w16-l5-q1',
        prompt: 'Which sentence combines honesty and persuasion best?',
        options: [
          'This is the best deal in history — decide now!',
          "I'd strongly encourage you to consider it. It fits your budget, although the second bedroom is small.",
          'Whatever, take it or leave it.',
        ],
        answerIndex: 1,
      },
      {
        kind: 'match',
        id: 'en-w16-l5-q2',
        prompt: 'Match each casual phrase with a more formal version.',
        pairs: [
          { left: "We're running late.", right: 'The delivery date will need to be revised.' },
          { left: "No way, that's wrong.", right: "With respect, I see it differently." },
          { left: 'Can you send it?', right: 'Would you mind sending it?' },
          { left: 'Sorry about that!', right: 'I apologise for the inconvenience.' },
        ],
      },
      {
        kind: 'typed',
        id: 'en-w16-l5-q3',
        prompt: 'Complete the recovery phrase: "Let me ___ that."',
        answers: ['rephrase', 'clarify', 'reword'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w16-l5-q4',
        prompt: 'Write the same proposal twice — formal (to a director) and casual (to a teammate): "Let\'s test a weekly live Q&A for buyers."',
        modelAnswer: "Formal: I'd like to propose a weekly live Q&A session for prospective buyers. I'd strongly encourage a four-week trial, as it would allow us to build trust before the first contact. Casual: How about a weekly live Q&A for buyers? Let's try it for a month and see how it goes.",
      },
    ],
    speaking: {
      prompt: 'Pitch an idea for two minutes: first formally to a director (one minute), then casually to a teammate (one minute). Include one honest drawback. If a word goes missing, use a recovery phrase on purpose.',
      seconds: 120,
    },
    realLife: 'This week, notice when you switch register (email vs chat vs meeting) and choose deliberately.',
    reviewIds: ['en-w11-l1-p3', 'en-w12-l1-p2', 'en-w13-l4-p3', 'en-w12-l3-p1'],
    english: {
      examples: [
        { weak: 'You must do it, trust me!', better: "I'd strongly encourage it, and I'm happy to explain the risks too.", note: 'Firm, honest, respectful.' },
        { weak: "No, that's stupid.", better: 'With respect, I think there may be a better option.', note: 'Formal disagreement.' },
        { weak: 'I mean, like, no, wait, ugh, forget it.', better: 'Let me rephrase that.', note: 'A calm recovery keeps the conversation going.' },
      ],
      readAloud:
        "I'd like to propose / a four-week trial. / With respect, / I think our current approach is too slow. / Let me rephrase that: / we could reach buyers earlier. / I'd strongly encourage us / to try it.",
      rewrite: {
        original: 'Hey, um, boss, so, like, I think we should, you know, do the live thing, it is, like, really cool, and, um, everybody does it, so we must, basically.',
        sample: "I'd like to propose a weekly live session for buyers. It would help us answer questions in real time and build trust. I'd suggest a one-month trial.",
      },
    },
  },
];
