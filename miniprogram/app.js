 App({
  globalData: {
    userInfo: null,
    userId: null,
    apiBase: 'http://localhost:5000/api' // 改为你自己后端的地址
  },
  onLaunch() {
    // 检查登录状态
    this.checkLogin();
  },
  checkLogin() {
    const userId = wx.getStorageSync('userId');
    if (userId) {
      this.globalData.userId = userId;
    } else {
      this.login();
    }
  },
  login() {
    wx.login({
      success: (res) => {
        if (res.code) {
          wx.request({
            url: `${this.globalData.apiBase}/login`,
            method: 'POST',
            data: { code: res.code },
            success: (res) => {
              if (res.data.code === 0) {
                const userId = res.data.data.user_id;
                this.globalData.userId = userId;
                wx.setStorageSync('userId', userId);
              } else {
                console.error('登录失败', res.data.msg);
              }
            }
          });
        } else {
          console.error('获取code失败');
        }
      }
    });
  }
});
