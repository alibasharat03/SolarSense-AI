// The dashboard and static demo share the same renderer. The Streamlit version
// sends only structured actions. API credentials stay in Python.
export default function render({ parentElement, data, setTriggerValue }) {
  const root = parentElement.querySelector("#solar");
  if (!root._dashboard) {
    root._dashboard = mount(root, data, (event) =>
      setTriggerValue("action", event),
    );
  }
  if (data.reply && data.reply.nonce !== root._lastReply) {
    root._lastReply = data.reply.nonce;
    root._dashboard.receive(data.reply);
  }
  const timer = setInterval(() => root._dashboard.refresh(), 15000);
  return () => clearInterval(timer);
}
