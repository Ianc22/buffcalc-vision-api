// web.app.py/static/firebase.js

// Firebase init
const firebaseConfig = {
  apiKey: "AIzaSyDmbv_wUGVk6Jj80l4jnH_pd2_RCtEZ_xk",
  authDomain: "aoem-buffcalc.firebaseapp.com",
  projectId: "aoem-buffcalc",
  storageBucket: "aoem-buffcalc.firebasestorage.app",
  messagingSenderId: "136539940844",
  appId: "1:136539940844:web:5fb46187e7db38c3b082c9"
};
firebase.initializeApp(firebaseConfig);

const db = firebase.firestore();
db.useEmulator("localhost", 8080);

const storage = firebase.storage(); 
storage.useEmulator("localhost", 9199);