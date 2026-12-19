// In <the repo's service registration file>, on the existing assistant registration:
services.AddAssistantCore(configuration.GetSection("Assistant"))
    .AddAssistantTool<GetProductTool>();
// The model sees a tool only when the repo's tool table has an active row with this exact name and a
// description (add it through the repo's tool screen or its assistant SQL), then the agent is re-published.
