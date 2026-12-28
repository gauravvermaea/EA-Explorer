// The demo's stand-in for keycloak-js: always signed in as the EA Administrator (a Super Admin), nothing sent anywhere.
export default class Keycloak {
  constructor() {
    this.authenticated = true; this.token = "demo-token";
    this.tokenParsed = { name: "EA Administrator", preferred_username: "admin", email: "admin@protea.example", exp: 4102444800 };
  }
  init() { return Promise.resolve(true); }
  updateToken() { return Promise.resolve(false); }
  login() { window.location.hash = "#/"; return Promise.resolve(); }
  logout() { window.location.hash = "#/"; return Promise.resolve(); }
  accountManagement() { return Promise.resolve(); }
  isTokenExpired() { return false; }
}
