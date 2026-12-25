const app = getApp();
Page({
  data: { userId: null },
  onShow() { this.setData({ userId: app.globalData.userId }); },
  switchToUser1() {
    app.globalData.userId = 1; wx.setStorageSync('userId', 1);
    wx.showToast({ title: '已切换发布者' }); 
    setTimeout(() => wx.switchTab({ url: '/pages/index/index' }), 1000);
  },
  switchToUser2() {
    app.globalData.userId = 2; wx.setStorageSync('userId', 2);
    wx.showToast({ title: '已切换接单者' }); 
    setTimeout(() => wx.switchTab({ url: '/pages/index/index' }), 1000);
  },
  goAiChat() {
    wx.navigateTo({ url: '/pages/ai_chat/ai_chat' });
  },
  logout() {
    wx.clearStorageSync(); app.globalData.userId = null;
    wx.showToast({ title: '已退出' }); 
    setTimeout(() => app.login(), 1000);
  }
});
