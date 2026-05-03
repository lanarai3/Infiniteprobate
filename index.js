const { Client, GatewayIntentBits, EmbedBuilder } = require('discord.js');

const client = new Client({
    intents: [
        GatewayIntentBits.Guilds,
        GatewayIntentBits.GuildMessages,
        GatewayIntentBits.MessageContent
    ]
});

// Load token from environment variable ONLY
const token = process.env.DISCORD_TOKEN;

client.once('ready', () => {
    console.log(`✅ Logged in as ${client.user.tag}`);
});

// Send probate alerts to a specific channel
async function sendProbateAlert(message) {
    const channelId = "1499975068200206409"; // Replace with your channel ID
    const channel = await client.channels.fetch(channelId);
    if (channel) {
        channel.send(`🔔 Probate Update: ${message}`);
    }
}

// Example: Run your check every minute
setInterval(() => {
    console.log("Checking records...");
    // sendProbateAlert("New record found for Case #12345");
}, 60000);

const userStates = {}; // Stores where each user is in the Q&A process

client.on('messageCreate', async (message) => {
    if (message.author.bot || !message.content.startsWith('!')) return;

    const args = message.content.slice(1).split(/ +/);
    const command = args.shift().toLowerCase();

    switch (command) {
        case 'start':
            userStates[message.author.id] = { step: 'decedent_name' };
            message.reply("🏛️ Probate Workflow Started.\nQuestion 1: What is the full legal name of the decedent?");
            break;

        case 'forms':
            message.reply("📂 Retrieving County Clerk Forms...\nPlease provide your County and State (e.g., !county Cook, IL).");
            break;

        case 'heirs':
            message.reply("👥 Heir Management Module\nUse !heir-add [Name] or !heir-remove [Name] to manage the estate members.");
            break;

        case 'publish':
            message.reply("📰 Publication Workflow\nI can prepare the 'Notice of Petition to Administer Estate'. Would you like to generate the draft?");
            break;

        case 'file':
            message.reply("📝 Filing Packet Preparation\nI can prepare documents, but you must submit them personally.");
            break;

        case 'occupancy':
            message.reply("🏠 Property Access Tracking\nWho currently has keys to the residence?");
            break;

        case 'status':
            message.reply("📈 Case Progress: 15% Complete\nNext Step: File Form DE-111.");
            break;

        case 'find':
            message.reply("🔍 Property Search\nProvide the last known address or Parcel ID.");
            break;

        case 'timeline':
            const timeline = new EmbedBuilder()
                .setTitle("📅 Probate Timeline")
                .setDescription("1. Petition → 2. Notice → 3. Inventory → 4. Debts → 5. Distribution")
                .setColor(0x00AE86);
            message.channel.send({ embeds: [timeline] });
            break;

        case 'lookup':
            message.reply("🔎 Searching public records... Please wait.");
            break;

        default:
            if (userStates[message.author.id]) {
                handleIntake(message);
            } else {
                message.reply("❓ Unknown command. Type !start to begin or !timeline to see the process.");
            }
    }
});

function handleIntake(message) {
    const state = userStates[message.author.id];
    if (state.step === 'decedent_name') {
        state.decedent = message.content;
        state.step = 'relationship';
        message.reply(`Recorded: ${state.decedent}.\nQuestion 2: What is your relationship to the deceased?`);
    }
    // Add more steps here...
}

client.login(token);
