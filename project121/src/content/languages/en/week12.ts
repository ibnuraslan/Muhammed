import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 12 — Register and negotiation: formal vs casual, channels, softening, proposals, agreement. */
export const EN_WEEK_12: Lesson[] = [
  {
    ...META,
    id: 'en-w12-l1',
    week: 12,
    order: 56,
    level: 'upper-intermediate',
    topic: 'Register and negotiation',
    title: 'Formal and casual register',
    objective: 'Choose a formal or casual version of a message depending on who you are talking to.',
    minutes: 12,
    prerequisites: ['en-w11-l5'],
    explanation:
      "Register means how formal your language is. With friends and close colleagues, casual language is natural. With new clients, senior people or in official messages, a more formal style shows respect. Neither is 'better' — the skill is choosing the one that fits. Formal English often uses longer, softer phrases; casual English is shorter and more direct.",
    vocab: [
      {
        id: 'en-w12-l1-p1',
        target: 'Would you mind …ing? (formal) / Can you …? (casual)',
        meaning: 'Two ways to make a request.',
        example: { target: 'Would you mind sending the contract again? / Can you resend the contract?', meaning: 'Requests in two registers.' },
      },
      {
        id: 'en-w12-l1-p2',
        target: "I'm afraid … (formal) / Sorry, … (casual)",
        meaning: 'Softens bad news.',
        example: { target: "I'm afraid the unit is no longer available. / Sorry, that flat's gone.", meaning: 'Bad news in two registers.' },
      },
      {
        id: 'en-w12-l1-p3',
        target: 'I apologise for the inconvenience. (formal) / Sorry about that! (casual)',
        meaning: 'Apologising in two registers.',
        example: { target: 'I apologise for the inconvenience caused by the delay.', meaning: 'Formal apology.' },
        register: 'formal',
      },
      {
        id: 'en-w12-l1-p4',
        target: 'Kind regards (formal) / Cheers / Thanks! (casual)',
        meaning: 'Email and message sign-offs.',
        example: { target: 'Kind regards, Amira', meaning: 'Formal sign-off.' },
      },
    ],
    practice: [
      {
        kind: 'match',
        id: 'en-w12-l1-q1',
        prompt: 'Match each casual phrase to its formal version.',
        pairs: [
          { left: 'Can you send it?', right: 'Would you mind sending it?' },
          { left: "Sorry, it's gone.", right: "I'm afraid it is no longer available." },
          { left: 'Sorry about that!', right: 'I apologise for the inconvenience.' },
          { left: 'Cheers', right: 'Kind regards' },
        ],
      },
      {
        kind: 'mcq',
        id: 'en-w12-l1-q2',
        prompt: 'Which is right for a first email to a new corporate client?',
        options: ['Hey! Quick q — u free tmrw?', 'Dear Ms Rahman, would you be available for a short call tomorrow?', 'Yo, call me.'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w12-l1-q3',
        prompt: 'Complete the formal request: "Would you ___ checking the figures?"',
        answers: ['mind'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w12-l1-q4',
        prompt: "Write the same message twice — casual (to a teammate) and formal (to a client): the photographer is ill and the shoot moves to next week.",
        modelAnswer: "Casual: Hey, bad news — the photographer's sick, so we're moving the shoot to next week. Sorry! Formal: I'm afraid our photographer is unwell, so we need to move the shoot to next week. I apologise for the inconvenience and will confirm a new date shortly.",
      },
    ],
    speaking: {
      prompt: 'Say the same three messages aloud in casual and then formal register (about 90 seconds in total): asking for a document, giving bad news, and apologising for a delay.',
      seconds: 90,
    },
    realLife: 'Before sending your next message, ask: "Who is this for?" and adjust the register.',
    reviewIds: ['en-w07-l2-p1', 'en-w02-l5-p5', 'en-w10-l4-p2'],
    english: {
      examples: [
        { weak: 'Send me the file now.', better: 'Would you mind sending me the file when you have a moment?', note: 'Formal register for clients and senior colleagues.' },
        { weak: 'Dear Sir, I would be most grateful if you might pass the salt.', better: 'Could you pass the salt?', note: 'Too formal for a casual situation sounds strange.' },
        { weak: 'No, impossible.', better: "I'm afraid that won't be possible this week.", note: '"I\'m afraid" softens refusals.' },
      ],
      readAloud:
        "Dear Mr Haddad, / I'm afraid the viewing on Thursday / will need to be rescheduled. / Would you mind / suggesting a time next week? / I apologise for the inconvenience. / Kind regards, / Yara.",
      rewrite: {
        original: 'hey so the thing is cancelled sorry lol, can u do another day, whatever works, thx',
        sample: "Hello, I'm afraid we need to cancel Thursday's appointment. Would another day next week work for you? Thank you for understanding.",
      },
    },
  },
  {
    ...META,
    id: 'en-w12-l2',
    week: 12,
    order: 57,
    level: 'upper-intermediate',
    topic: 'Register and negotiation',
    title: 'Email, chat or meeting?',
    objective: 'Adapt the same message for email, chat and a spoken meeting.',
    minutes: 13,
    prerequisites: ['en-w12-l1'],
    explanation:
      "Each channel has its own style. Emails need a clear subject, a greeting, a short purpose line and a sign-off. Chat messages are short, friendly and often start with the point. In meetings, you speak in complete sentences, signpost, and summarise. Adapting your message to the channel makes you sound natural everywhere.",
    vocab: [
      {
        id: 'en-w12-l2-p1',
        target: "I hope you're well.",
        meaning: 'A common, friendly email opener (not used in chat or meetings).',
        example: { target: "Hi Leena, I hope you're well.", meaning: 'Email greeting.' },
      },
      {
        id: 'en-w12-l2-p2',
        target: 'I\'m following up on …',
        meaning: 'Refers back to an earlier message or meeting.',
        example: { target: "I'm following up on our call about the brochure.", meaning: 'Follow-up email.' },
      },
      {
        id: 'en-w12-l2-p3',
        target: 'Please find attached …',
        meaning: 'Introduces an attachment in a formal email.',
        example: { target: 'Please find attached the updated price list.', meaning: 'Attachment.' },
        register: 'formal',
      },
      {
        id: 'en-w12-l2-p4',
        target: 'Quick question: …',
        meaning: 'A casual chat opener that gets straight to the point.',
        example: { target: 'Quick question: is the shoot still at 10?', meaning: 'Chat.' },
        register: 'informal',
      },
      {
        id: 'en-w12-l2-p5',
        target: 'As we discussed, …',
        meaning: 'Refers to an earlier conversation (email or meeting).',
        example: { target: 'As we discussed, the launch is on the 3rd.', meaning: 'Reference to earlier talk.' },
      },
    ],
    practice: [
      {
        kind: 'match',
        id: 'en-w12-l2-q1',
        prompt: 'Match each phrase to the channel where it fits best.',
        pairs: [
          { left: 'Please find attached the contract.', right: 'Formal email' },
          { left: 'Quick question: are we still on for 3?', right: 'Team chat' },
          { left: "Let's move on to the next item.", right: 'Meeting' },
          { left: "I'm following up on yesterday's call.", right: 'Follow-up email' },
        ],
      },
      {
        kind: 'typed',
        id: 'en-w12-l2-q2',
        prompt: 'Complete: "Please find ___ the floor plans."',
        answers: ['attached'],
      },
      {
        kind: 'typed',
        id: 'en-w12-l2-q3',
        prompt: 'Complete: "I\'m following ___ on our conversation last week."',
        answers: ['up'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w12-l2-q4',
        prompt: 'Write the message "We need the final logo files by Friday" as (a) a short email and (b) a chat message.',
        modelAnswer: "(a) Subject: Final logo files. Hi Omar, I hope you're well. I'm following up on the branding project — could you send the final logo files by Friday? Thank you in advance. Kind regards, Lina. (b) Hi Omar! Quick question: can you send the final logo files by Friday? Thanks!",
      },
    ],
    speaking: {
      prompt: 'Say aloud how you would raise the same issue (a delayed delivery) in a meeting: signpost, explain, propose, and summarise — about 60–90 seconds.',
      seconds: 90,
    },
    writing: 'Write a real follow-up email you need to send this week, using a clear subject line and a one-sentence purpose.',
    realLife: 'Look at your last three emails. Does each have a clear purpose sentence near the top?',
    reviewIds: ['en-w12-l1-p4', 'en-w07-l5-p2', 'en-w08-l5-p3'],
    english: {
      examples: [
        { weak: 'Hello, dear, I write you this email because of the reason of the files.', better: "Hi Sam, I'm writing about the files for the brochure.", note: 'Purpose in the first sentence.' },
        { weak: 'Good morning, I hope this message finds you well, I wanted to ask… (in team chat)', better: 'Morning! Quick question: …', note: 'Chat can be short and direct.' },
        { weak: '(in a meeting) Please find attached my opinion.', better: 'I have one suggestion on this point.', note: 'Spoken language is different from email language.' },
      ],
      readAloud:
        "Hi Daniel, / I hope you're well. / I'm following up on our call about the summer campaign. / Please find attached / the draft schedule. / As we discussed, / filming starts on the 10th. / Best regards, / Hana.",
      rewrite: {
        original: 'Hello, I am writing this email to you, um, to say about the meeting, that we had, and the things, the schedule stuff, I attach, please see.',
        sample: "Hello, I'm following up on our meeting. Please find attached the updated schedule.",
      },
    },
  },
  {
    ...META,
    id: 'en-w12-l3',
    week: 12,
    order: 58,
    level: 'upper-intermediate',
    topic: 'Register and negotiation',
    title: 'Softening requests and suggestions',
    objective: 'Make requests and suggestions sound polite with softening language.',
    minutes: 12,
    prerequisites: ['en-w12-l2'],
    explanation:
      "Direct requests can sound demanding in English, even when you do not mean them that way. Softeners like 'I was wondering if', 'Would it be possible' and 'a bit' make requests polite without making them unclear. Keep the main request clear — softening changes the tone, not the message.",
    vocab: [
      {
        id: 'en-w12-l3-p1',
        target: 'I was wondering if …',
        meaning: 'A very polite way to ask for something.',
        example: { target: 'I was wondering if we could move the call to 3 p.m.', meaning: 'Polite request.' },
      },
      {
        id: 'en-w12-l3-p2',
        target: 'Would it be possible to …?',
        meaning: 'A polite request, often for exceptions or changes.',
        example: { target: 'Would it be possible to get the photos a day earlier?', meaning: 'Polite request.' },
      },
      {
        id: 'en-w12-l3-p3',
        target: 'It might be better to …',
        meaning: 'A soft suggestion.',
        example: { target: 'It might be better to film in the morning when the light is softer.', meaning: 'Soft suggestion.' },
      },
      {
        id: 'en-w12-l3-p4',
        target: 'a bit / slightly',
        meaning: 'Softens criticism or problems.',
        example: { target: 'The intro is a bit long.', meaning: 'Softened feedback.' },
      },
      {
        id: 'en-w12-l3-p5',
        target: 'Do you think you could …?',
        meaning: 'A friendly, polite request.',
        example: { target: 'Do you think you could check the subtitles today?', meaning: 'Friendly request.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w12-l3-q1',
        prompt: 'Which feedback is polite and still clear?',
        options: ['The video is bad and boring.', 'The intro is a bit long. It might be better to start with the view.', 'Maybe, perhaps, possibly, it could be slightly… I don\'t know.'],
        answerIndex: 1,
        explanation: 'Softened, but the message (shorten the intro) is still clear.',
      },
      {
        kind: 'typed',
        id: 'en-w12-l3-q2',
        prompt: 'Complete: "I was ___ if you could send the invoice again."',
        answers: ['wondering'],
      },
      {
        kind: 'typed',
        id: 'en-w12-l3-q3',
        prompt: 'Complete: "Would it be ___ to extend the deadline?"',
        answers: ['possible'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w12-l3-q4',
        prompt: "Soften these: 'Change the music.' / 'Your caption is too long.' / 'Send it today.'",
        modelAnswer: "It might be better to try different music. / The caption is a bit long — could we shorten it? / Do you think you could send it today?",
      },
    ],
    speaking: {
      prompt: 'Give polite feedback on an imaginary colleague\'s video for 60–90 seconds: one positive point, two softened suggestions, and a polite request with a deadline.',
      seconds: 90,
    },
    realLife: 'Use "I was wondering if…" or "Would it be possible to…?" in your next request to someone senior or new.',
    reviewIds: ['en-w12-l1-p1', 'en-w09-l3-p3', 'en-w07-l2-p4'],
    english: {
      examples: [
        { weak: 'Give me a discount.', better: 'Would it be possible to discuss the price?', note: 'Soft but clear.' },
        { weak: 'Your design is wrong.', better: 'The colours are slightly different from the brand guide.', note: 'Specific and softened.' },
        { weak: 'Call me now.', better: 'Do you think you could call me when you have five minutes?', note: 'Friendly request.' },
      ],
      readAloud:
        "Thanks for the draft. / The story works really well. / The opening is a bit slow, / so it might be better to start with the view. / Do you think you could send / a new version by Thursday?",
      rewrite: {
        original: 'The video is too long and the music is bad, change it and send it today.',
        sample: 'The video is a bit long, and it might be better to try different music. Do you think you could send a new version today?',
      },
    },
  },
  {
    ...META,
    id: 'en-w12-l4',
    week: 12,
    order: 59,
    level: 'upper-intermediate',
    topic: 'Register and negotiation',
    title: 'Negotiating: proposals and conditions',
    objective: 'Make proposals, set conditions and respond to offers politely.',
    minutes: 15,
    prerequisites: ['en-w12-l3'],
    explanation:
      "Negotiation is a conversation to find a deal that works for both sides. Use conditional language: 'We could… if you…'. Say no softly ('I'm afraid that's a bit outside our budget') and always follow with an alternative. Ask about flexibility rather than making demands. Calm pauses are powerful in negotiation — you don't need to fill every silence.",
    vocab: [
      {
        id: 'en-w12-l4-p1',
        target: 'What if we …?',
        meaning: 'Introduces a proposal gently.',
        example: { target: 'What if we shot three videos instead of five?', meaning: 'Proposal.' },
      },
      {
        id: 'en-w12-l4-p2',
        target: 'We could … if you …',
        meaning: 'A conditional offer: something in exchange for something.',
        example: { target: 'We could lower the price if you sign a six-month contract.', meaning: 'Conditional offer.' },
      },
      {
        id: 'en-w12-l4-p3',
        target: "I'm afraid that's a bit outside our budget.",
        meaning: 'Says no to a price politely.',
        example: { target: "I'm afraid that's a bit outside our budget. Is there any flexibility?", meaning: 'Polite refusal.' },
      },
      {
        id: 'en-w12-l4-p4',
        target: 'Would you be open to …?',
        meaning: 'Asks if the other side will consider an option.',
        example: { target: 'Would you be open to paying half upfront?', meaning: 'Exploring options.' },
      },
      {
        id: 'en-w12-l4-p5',
        target: 'Is there any flexibility on …?',
        meaning: 'Asks if a term can change.',
        example: { target: 'Is there any flexibility on the delivery date?', meaning: 'Asking for flexibility.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w12-l4-q1',
        prompt: 'Which is a conditional offer?',
        options: ['Lower the price.', 'We could include an extra video if you confirm by Friday.', 'No.'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w12-l4-q2',
        prompt: 'Complete: "Is there any ___ on the price?"',
        answers: ['flexibility', 'room', 'movement'],
      },
      {
        kind: 'typed',
        id: 'en-w12-l4-q3',
        prompt: 'Complete: "Would you be ___ to a shorter contract?"',
        answers: ['open'],
      },
    ],
    roleplay: [
      {
        id: 'en-w12-l4-n1',
        speaker: 'Videographer (supplier)',
        target: 'For the full package — ten property videos — our price is 5,000.',
        meaning: 'A supplier gives a price above your budget.',
        choices: [
          {
            text: "Thank you. I'm afraid that's a bit outside our budget. Is there any flexibility on the price?",
            meaning: 'Polite refusal and a question.',
            next: 'en-w12-l4-n2',
            ok: true,
            feedback: 'Calm, polite, and keeps the conversation open.',
          },
          {
            text: "That's crazy. Way too expensive.",
            meaning: 'Rude.',
            next: 'en-w12-l4-n2',
            ok: false,
            feedback: 'Too blunt. Use a softer phrase and ask about flexibility.',
          },
        ],
      },
      {
        id: 'en-w12-l4-n2',
        speaker: 'Videographer',
        target: 'There might be a little flexibility. What budget did you have in mind?',
        meaning: 'The supplier asks for your number.',
        choices: [
          {
            text: 'Our budget is closer to 4,000. What if we reduced the package to eight videos?',
            meaning: 'Gives a number and a proposal.',
            next: 'en-w12-l4-n3',
            ok: true,
            feedback: 'Clear number plus a creative proposal.',
          },
          {
            text: 'Um, less, like, much less, you know, whatever is cheap.',
            meaning: 'Vague.',
            next: 'en-w12-l4-n3',
            ok: false,
            feedback: 'Give a clear number. Vague answers weaken your position.',
          },
        ],
      },
      {
        id: 'en-w12-l4-n3',
        speaker: 'Videographer',
        target: 'Eight videos for 4,000 is tight. I could do 4,300.',
        meaning: 'A counter-offer.',
        choices: [
          {
            text: '(pause) We could agree to 4,300 if you include the raw footage. Would you be open to that?',
            meaning: 'A pause, then a conditional offer.',
            next: 'en-w12-l4-n4',
            ok: true,
            feedback: 'The calm pause and conditional offer create a fair exchange.',
          },
          {
            text: 'Okay, okay, fine, yes, anything.',
            meaning: 'Accepts too quickly without exploring.',
            next: 'en-w12-l4-n4',
            ok: false,
            feedback: "You can accept, but it's worth asking for something in return.",
          },
        ],
      },
      {
        id: 'en-w12-l4-n4',
        speaker: 'Videographer',
        target: 'Raw footage included — yes, that works for me.',
        meaning: 'The supplier agrees.',
        choices: [
          {
            text: "Great. So we're agreed: eight videos plus raw footage for 4,300. I'll put that in writing today.",
            meaning: 'Summarises and confirms in writing.',
            next: null,
            ok: true,
            feedback: 'Always summarise the deal and confirm it in writing.',
          },
          {
            text: 'Cool, bye.',
            meaning: 'No confirmation.',
            next: null,
            ok: false,
            feedback: 'Summarise the agreed terms before you finish.',
          },
        ],
      },
    ],
    speaking: {
      prompt: 'Act out a negotiation for 90–120 seconds (both sides): booking a venue, buying equipment, or agreeing a freelance fee. Use a polite refusal, a conditional offer, a flexibility question and a summary.',
      seconds: 120,
    },
    realLife: 'Next time you agree a price or deadline, ask once: "Is there any flexibility on…?"',
    reviewIds: ['en-w12-l3-p2', 'en-w11-l3-p3', 'en-w09-l5-p4'],
    english: {
      examples: [
        { weak: 'Too expensive. Lower.', better: "I'm afraid that's a bit outside our budget. Is there any flexibility?", note: 'Polite refusal + question.' },
        { weak: 'Give me more videos for free.', better: 'We could sign today if you include one extra video.', note: 'Exchange, not demand.' },
        { weak: 'Um, okay, um, so, um…', better: '(calm pause) Let me think about that for a moment.', note: 'Silence is a normal part of negotiation.' },
      ],
      readAloud:
        "Thank you for the offer. / I'm afraid it's a bit outside our budget. / Is there any flexibility on the price? / What if we reduced the number of videos? / We could confirm today / if you include the raw footage.",
      rewrite: {
        original: 'No, no, that is, like, too much money, you know, can you make it, like, cheaper or something, please, I don\'t know, less?',
        sample: "I'm afraid that's above our budget. Would you be open to a lower price if we reduce the number of videos?",
      },
    },
  },
  {
    ...META,
    id: 'en-w12-l5',
    week: 12,
    order: 60,
    level: 'upper-intermediate',
    topic: 'Register and negotiation',
    title: 'Reaching and confirming an agreement',
    objective: 'Find middle ground, confirm an agreement clearly and follow up in writing.',
    minutes: 13,
    prerequisites: ['en-w12-l4'],
    explanation:
      "The end of a negotiation needs extra clarity. Show where you can meet, state the agreement as a list of terms, and confirm in writing. 'So we're agreed' turns a discussion into a decision. A short written summary afterwards prevents misunderstandings and is a professional habit.",
    vocab: [
      {
        id: 'en-w12-l5-p1',
        target: "Let's meet halfway.",
        meaning: 'Suggests both sides compromise equally.',
        example: { target: "You said 10 days and we said 6. Let's meet halfway at 8.", meaning: 'Compromise.' },
      },
      {
        id: 'en-w12-l5-p2',
        target: 'That works for us.',
        meaning: 'Accepts a proposal.',
        example: { target: 'Delivery on the 20th? That works for us.', meaning: 'Acceptance.' },
      },
      {
        id: 'en-w12-l5-p3',
        target: "So we're agreed: …",
        meaning: 'Summarises the final terms.',
        example: { target: "So we're agreed: six videos, delivered by the 20th, for the price we discussed.", meaning: 'Summary of terms.' },
      },
      {
        id: 'en-w12-l5-p4',
        target: "I'll put that in writing.",
        meaning: 'Promises a written confirmation.',
        example: { target: "Great. I'll put that in writing and send it this afternoon.", meaning: 'Written follow-up.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w12-l5-q1',
        prompt: 'What should you do right after reaching an agreement?',
        options: ['Change the subject', 'Summarise the terms and confirm them in writing', 'Ask for more'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w12-l5-q2',
        prompt: 'Complete: "Let\'s meet ___ on the delivery date."',
        answers: ['halfway', 'in the middle'],
      },
      {
        kind: 'typed',
        id: 'en-w12-l5-q3',
        prompt: 'Complete: "So we\'re ___: two shoots, one edit, delivered in May."',
        answers: ['agreed'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w12-l5-q4',
        prompt: 'Write a short confirmation email after agreeing with a designer: 4 social graphics, delivered Monday, two rounds of edits.',
        modelAnswer: "Hi Rania, thanks for today's call. As we discussed, here is a summary of what we agreed: four social media graphics, delivered on Monday, with up to two rounds of edits. Please let me know if anything is missing. Kind regards, Adam.",
      },
    ],
    speaking: {
      prompt: 'Imagine you just finished a negotiation. Summarise the agreement aloud in 60–90 seconds: what each side gives, dates, and next steps. Finish with "I\'ll put that in writing."',
      seconds: 90,
    },
    writing: 'Write a confirmation message for any real agreement you made recently (even a small one with a friend).',
    realLife: 'After your next verbal agreement at work, send a two-line written summary.',
    reviewIds: ['en-w12-l4-p2', 'en-w07-l5-p4', 'en-w12-l2-p5'],
    english: {
      examples: [
        { weak: 'Okay, yes, fine, all good, bye.', better: "So we're agreed: three videos by the 10th. I'll put that in writing.", note: 'Summarise before closing.' },
        { weak: 'You want 10, I want 6, so, I don\'t know.', better: "Let's meet halfway at 8.", note: 'Propose a fair middle.' },
        { weak: 'Yes, maybe, possibly okay.', better: 'That works for us.', note: 'Clear acceptance.' },
      ],
      readAloud:
        "That works for us. / So we're agreed: / eight videos, / delivered by the end of the month, / with the raw footage included. / I'll put that in writing / and send it today.",
      rewrite: {
        original: 'So, um, yeah, I think we kind of agree on, like, the videos and the price and stuff, and the date, more or less, so it is okay, I guess, yeah?',
        sample: "So we're agreed on eight videos, the price and the delivery date of the 30th. I'll confirm it all by email.",
      },
    },
  },
];
