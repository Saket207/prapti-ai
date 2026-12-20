const QUESTIONS = [
  ["I have no photo of my item. Can I still report it?", "Yes. A few words are enough, for example “black bottle with a dent”. Prapti can compare your words with the photos of found items. A photo makes the result better."],
  ["What if somebody says that my item is theirs?", "They must answer the finder’s question. They get three tries for an item, even if they send a new report. After that, only the campus desk can help them."],
  ["What question should a finder ask?", "Ask about something that the photo does not show. Good examples: “What is in the front pocket?” or “Which sticker is inside?”"],
  ["Who sees my name?", "Other students do not see it. They see the safe photo, the words, the place and the time."],
  ["What happens when nothing matches?", "Your report stays open. When somebody reports an item that is a strong match, Prapti sends you an email."],
];

export function Questions() {
  return (
    <section className="questions">
      <div className="shell questions-grid">
        <h2>Good questions</h2>
        <div>
          {QUESTIONS.map(([q, a]) => (
            <details key={q} name="questions">
              <summary>{q}</summary>
              <p>{a}</p>
            </details>
          ))}
        </div>
      </div>
    </section>
  );
}
