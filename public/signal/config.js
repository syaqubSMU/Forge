/* Tells the pages where the engine is. Live is the default: every search goes to the FORGE SIGNAL server on Render,
   which holds the Claude key and applies its own access codes and daily limits.
   api   the engine's address. When the engine serves these pages itself it answers /config.js with {live: true, api: ""}.
         Pages hosted elsewhere must be listed in the engine's FORGE_CORS_ORIGINS setting.
   live:false is only for a copy with no engine: Find funding then says live search is not connected. Nothing is ever simulated. */
window.SIGNAL = { live: true, api: "https://forge-signal.onrender.com" };
