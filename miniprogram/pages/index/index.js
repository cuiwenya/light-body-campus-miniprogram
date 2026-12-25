const app = getApp();
Page({
  data: {
    tasks: [],
    recommendTasks: [],
    myLat: null,
    myLng: null
},

onShow() {
    this.getMyLocation().then(() => {
        this.loadTasks();
        this.loadRecommend();
    });
},

getMyLocation() {
  return new Promise((resolve) => {
    wx.getLocation({
      type: 'gcj02',
      success: (res) => {
        this.setData({ myLat: res.latitude, myLng: res.longitude });
        resolve();
      },
      fail: () => {
        // 定位失败，提示用户可以手动选点
        wx.showModal({
          title: '定位失败',
          content: '自动获取位置失败，是否手动选择位置以便使用就近推荐？',
          success: (modalRes) => {
            if (modalRes.confirm) {
              wx.chooseLocation({
                success: (res) => {
                  this.setData({ myLat: res.latitude, myLng: res.longitude });
                  resolve();
                },
                fail: () => {
                  wx.showToast({ title: '未选择位置，无法展示距离', icon: 'none' });
                  resolve();
                }
              });
            } else {
              wx.showToast({ title: '未获取位置，无法展示距离', icon: 'none' });
              resolve();
            }
          }
        });
      }
    });
  });
},

// 删除原有的 requestLocation 方法，不再需要

requestLocation(resolve) {
  wx.getLocation({
      type: 'gcj02',
      success: (res) => {
          this.setData({
              myLat: res.latitude,
              myLng: res.longitude
          });
          resolve();
      },
      fail: () => {
          // 失败再尝试一次 authorize
          wx.authorize({
              scope: 'scope.userLocation',
              success: () => {
                  wx.getLocation({
                      type: 'gcj02',
                      success: (res) => {
                          this.setData({
                              myLat: res.latitude,
                              myLng: res.longitude
                          });
                          resolve();
                      },
                      fail: () => {
                          resolve();
                      }
                  });
              },
              fail: () => {
                  wx.showToast({ title: '无法获取位置', icon: 'none' });
                  resolve();
              }
          });
      }
  });
},

loadTasks() {
    const { myLat, myLng } = this.data;
    let url = `${app.globalData.apiBase}/tasks?user_id=${app.globalData.userId || ''}`;
    if (myLat !== null && myLng !== null) {
        url += `&lat=${myLat}&lng=${myLng}`;
    }
    wx.request({
        url,
        success: (res) => {
            if (res.data.code === 0) {
                // 格式化距离显示
                const tasks = res.data.data.map(task => {
                    if (task.distance !== null && task.distance !== undefined) {
                        if (task.distance < 1000) {
                            task.distance_text = task.distance + 'm';
                        } else {
                            task.distance_text = (task.distance / 1000).toFixed(1) + 'km';
                        }
                    } else {
                        task.distance_text = '';
                    }
                    return task;
                });
                this.setData({ tasks });
            }
        }
    });
},
  loadRecommend() {
    if (!app.globalData.userId) return;
    wx.request({
      url: `${app.globalData.apiBase}/recommend/cf?user_id=${app.globalData.userId}`,
      success: (res) => {
        if (res.data.code === 0) this.setData({ recommendTasks: res.data.data });
      }
    });
  },
  takeTask(e) {
    const taskId = e.currentTarget.dataset.id;
    wx.request({
      url: `${app.globalData.apiBase}/tasks/${taskId}/take`,
      method: 'POST',
      data: { user_id: app.globalData.userId },
      success: (res) => {
        wx.showToast({ title: res.data.msg, icon: res.data.code===0?'success':'none' });
        if (res.data.code === 0) {
          this.loadTasks();
          this.loadRecommend();
        }
      }
    });
  },
  openMap(e) {
    const taskId = e.currentTarget.dataset.id;
    wx.navigateTo({ url: `/pages/map/map?taskId=${taskId}` });
  }
});
