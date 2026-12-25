const app = getApp();
Page({
  data: {
    aiText: '',
    title: '', description: '', reward: '', location: '', tags: '',
    aiLoading: false
  },
  onAiTextInput(e) { this.setData({ aiText: e.detail.value }); },
  onTitleInput(e) { this.setData({ title: e.detail.value }); },
  onDescInput(e) { this.setData({ description: e.detail.value }); },
  onRewardInput(e) { this.setData({ reward: e.detail.value }); },
  onLocationInput(e) { this.setData({ location: e.detail.value }); },
  onTagsInput(e) { this.setData({ tags: e.detail.value }); },
  getLocation() {
    return new Promise((resolve, reject) => {
        wx.getLocation({
            type: 'gcj02',
            success: (res) => resolve({ lat: res.latitude, lng: res.longitude }),
            fail: () => resolve({ lat: null, lng: null }) // 失败也继续
        });
    });
},

async submit() {
    if (!this.data.title) {
        wx.showToast({ title: '标题不能为空', icon: 'none' });
        return;
    }
    if (!app.globalData.userId) {
        wx.showToast({ title: '请先登录', icon: 'none' });
        return;
    }

    // 获取位置（如果已授权）
    let lat = null, lng = null;
    try {
        const loc = await this.getLocation();
        lat = loc.lat;
        lng = loc.lng;
    } catch (e) {}

    wx.request({
        url: `${app.globalData.apiBase}/tasks`,
        method: 'POST',
        data: {
            user_id: app.globalData.userId,
            title: this.data.title,
            description: this.data.description,
            reward: this.data.reward,
            location: this.data.location,
            tags: this.data.tags,
            lat,   // 新增
            lng    // 新增
        },
        success: (res) => {
            if (res.data.code === 0) {
                wx.showToast({ title: '发布成功', icon: 'success' });
                setTimeout(() => wx.switchTab({ url: '/pages/index/index' }), 1500);
            } else {
                wx.showToast({ title: res.data.msg, icon: 'none' });
            }
        }
    });
},
  // 调用一句话生成接口
  generateByAI() {
    const aiText = this.data.aiText.trim();
    if (!aiText) {
      wx.showToast({ title: '请输入任务描述', icon: 'none' });
      return;
    }
    this.setData({ aiLoading: true });
    wx.request({
      url: `${app.globalData.apiBase}/ai/suggest_full`,
      method: 'POST',
      data: { text: aiText },
      success: (res) => {
        this.setData({ aiLoading: false });
        if (res.data.code === 0) {
          const { title, description, reward, location, tags } = res.data.data;
          this.setData({
            title: title || '',
            description: description || '',
            reward: String(reward || ''),
            location: location || '',
            tags: tags || ''
          });
          wx.showToast({ title: 'AI 已填充', icon: 'success' });
        } else {
          wx.showToast({ title: 'AI 生成失败', icon: 'none' });
        }
      },
      fail: () => {
        this.setData({ aiLoading: false });
        wx.showToast({ title: '网络错误', icon: 'none' });
      }
    });
  },

  submit() {
    if (!this.data.title) { wx.showToast({ title: '标题不能为空', icon: 'none' }); return; }
    if (!app.globalData.userId) { wx.showToast({ title: '请先登录', icon: 'none' }); return; }
    wx.request({
      url: `${app.globalData.apiBase}/tasks`,
      method: 'POST',
      data: {
        user_id: app.globalData.userId,
        title: this.data.title,
        description: this.data.description,
        reward: this.data.reward,
        location: this.data.location,
        tags: this.data.tags
      },
      success: (res) => {
        if (res.data.code === 0) {
          wx.showToast({ title: '发布成功', icon: 'success' });
          setTimeout(() => wx.switchTab({ url: '/pages/index/index' }), 1500);
        } else {
          wx.showToast({ title: res.data.msg, icon: 'none' });
        }
      }
    });
  }
});
