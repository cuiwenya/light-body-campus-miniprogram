const app = getApp();
Page({
  data: {
    messages: [],
    inputText: '',
    loading: false
  },
  onLoad() {
    // 初始问候
    this.setData({
      messages: [{
        role: 'ai',
        content: '你好！我是校园帮帮助手，有什么可以帮你？'
      }]
    });
  },
  onInput(e) {
    this.setData({ inputText: e.detail.value });
  },
  send() {
    const text = this.data.inputText.trim();
    if (!text) return;
    // 展示用户消息
    const messages = this.data.messages.concat({ role: 'user', content: text });
    this.setData({ messages, inputText: '', loading: true });
    
    wx.request({
      url: `${app.globalData.apiBase}/ai/chat`,
      method: 'POST',
      data: { question: text },
      success: (res) => {
        this.setData({ loading: false });
        if (res.data.code === 0) {
          const reply = res.data.data.answer;
          this.setData({
            messages: this.data.messages.concat({ role: 'ai', content: reply })
          });
        } else {
          wx.showToast({ title: 'AI 暂时无法回答', icon: 'none' });
        }
      },
      fail: () => {
        this.setData({ loading: false });
        wx.showToast({ title: '网络错误', icon: 'none' });
      }
    });
  },
  // 滚动到底部
  onMessageListUpdate() {
    const query = wx.createSelectorQuery();
    query.select('#msg-list').boundingClientRect();
    query.selectViewport().scrollOffset();
    query.exec((res) => {
      if (res[0]) {
        wx.pageScrollTo({
          scrollTop: res[0].height,
          duration: 200
        });
      }
    });
  }
});
