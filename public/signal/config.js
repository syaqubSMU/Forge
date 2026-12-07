/* Tells the pages where the engine is.
   live:false  a demonstration copy (GitHub Pages, the design-review preview): a blank guided search runs a simulated search,
               then the recorded example's results are shown, labelled as demonstration results (decision D7).
   live:true   the pages call the API. When the backend serves these pages itself it answers /config.js with
               {live: true, api: ""} (same address). If the pages are hosted elsewhere, set api to the backend's
               address, e.g. {live: true, api: "https://your-backend.example.com"}, and list the pages' address
               in the backend's FORGE_CORS_ORIGINS setting. */
window.SIGNAL = { live: false, api: "" };
