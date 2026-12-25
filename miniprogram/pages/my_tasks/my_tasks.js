const app = getApp();
Page({
  data: {
    published: [],
    taken: []
  },
  onShow() { this.loadMyTasks(); },
  loadMyTasks() {
    wx.request({
      url: `${app.globalData.apiBase}/my/tasks?user_id=${app.globalData.userId || ''}`,
      success: (res) => {
        if (res.data.code === 0) {
          this.setData({
            published: res.data.data.published,
            taken: res.data.data.taken
          });
        }
      }
    });
  },
  // 接单者申请完成
  requestComplete(e) {
    const taskId = e.currentTarget.dataset.id;
    wx.request({
      url: `${app.globalData.apiBase}/tasks/${taskId}/request_complete`,
      method: 'POST',
      data: { user_id: app.globalData.userId },
      success: (res) => {
        wx.showToast({ title: res.data.msg, icon: res.data.code===0?'success':'none' });
        if (res.data.code === 0) this.loadMyTasks();
      }
    });
  },
  // 发布者确认完成
  confirmComplete(e) {
    const taskId = e.currentTarget.dataset.id;
    wx.request({
      url: `${app.globalData.apiBase}/tasks/${taskId}/confirm_complete`,
      method: 'POST',
      data: { user_id: app.globalData.userId },
      success: (res) => {
        wx.showToast({ title: res.data.msg, icon: res.data.code===0?'success':'none' });
        if (res.data.code === 0) this.loadMyTasks();
      }
    });
  },
  // 跳转评价（可自行扩展评价页）
  goEvaluate(e) {
    const { taskId, toUserId } = e.currentTarget.dataset;
    wx.showModal({
      title: '评价',
      editable: true,
      placeholderText: '输入评价内容',
      success: (res) => {
        if (res.confirm) {
          wx.request({
            url: `${app.globalData.apiBase}/evaluate`,
            method: 'POST',
            data: {
              user_id: app.globalData.userId,
              task_id: taskId,
              to_user_id: toUserId,
              rating: 5,
              comment: res.content
            },
            success: () => wx.showToast({ title: '评价成功' })
          });
        }
      }
    });
  },
  openMap(e) {
    const taskId = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/map/map?taskId=${taskId}` });
  }
});
