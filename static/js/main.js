// ===== DOM ELEMENTS =====
const DOM = {
    sidebar: document.getElementById('sidebar'),
    mainContent: document.getElementById('mainContent'),
    dropdownMenu: document.getElementById('dropdownMenu'),
    userAvatar: document.getElementById('userAvatar')
};

// ===== STATE  =====
const state = {
    loadedComments: new Set()
};

// ===== TIME FUNCTIONS =====
function formatDate(dateString) {
    if (!dateString) return 'Unknown';
    
    try {
        const date = new Date(dateString + 'Z');
        const now = new Date();
        const diff = now.getTime() - date.getTime();
        
        const seconds = Math.floor(diff / 1000);
        const minutes = Math.floor(seconds / 60);
        const hours = Math.floor(minutes / 60);
        const days = Math.floor(hours / 24);
        
        if (seconds < 60) return 'Just now';
        if (minutes < 60) return `${minutes} minute${minutes === 1 ? '' : 's'} ago`;
        if (hours < 24) return `${hours} hour${hours === 1 ? '' : 's'} ago`;
        if (days === 1) return 'Yesterday';
        if (days < 7) return `${days} days ago`;
        if (days < 30) return `${Math.floor(days / 7)} week${Math.floor(days / 7) === 1 ? '' : 's'} ago`;
        
        return date.toLocaleDateString(undefined, {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        });
    } catch (e) {
        console.error('Error formatting date:', e, dateString);
        return dateString;
    }
}

function formatDateTime(dateString) {
    if (!dateString) return 'Unknown';
    
    try {
        const date = new Date(dateString + 'Z');
        return date.toLocaleDateString(undefined, {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        }) + ' ' + date.toLocaleTimeString(undefined, {
            hour: '2-digit',
            minute: '2-digit'
        });
    } catch (e) {
        console.error('Error formatting datetime:', e, dateString);
        return dateString;
    }
}

function getFileIcon(filename) {
    const extension = getFileExtension(filename);
    const iconMap = {
        'pdf': '📕',
        'doc': '📄',
        'docx': '📄',
        'jpg': '🖼️',
        'jpeg': '🖼️',
        'png': '🖼️',
        'gif': '🖼️',
        'zip': '📦',
        'rar': '📦',
        'txt': '📝',
        'mp4': '🎬',
        'avi': '🎬',
        'mov': '🎬',
        'mp3': '🎵',
        'wav': '🎵'
    };
    
    return iconMap[extension] || '📎';
}

function getFileExtension(filename) {
    return filename.split('.').pop().toLowerCase();
}

function copyClassCode(code) {
    if (!code) {
        console.error('No class code provided');
        return;
    }
        
        navigator.clipboard.writeText(code).then(() => {
            showAlert(`Class code "${code}" copied to clipboard!`, 'success');
        
        const buttons = document.querySelectorAll('.btn-copy-code');
        buttons.forEach(button => {
            const originalText = button.textContent;
            button.textContent = 'Copied!';
            button.style.background = '#10b981';
            button.style.color = 'white';
            
            setTimeout(() => {
                button.textContent = originalText;
                button.style.background = '';
                button.style.color = '';
            }, 2000);
        });
    }).catch((err) => {
        console.error('Failed to copy class code:', err);
        
        const textArea = document.createElement('textarea');
        textArea.value = code;
        document.body.appendChild(textArea);
        textArea.select();
        
        try {
            const successful = document.execCommand('copy');
            if (successful) {
                showAlert(`Class code "${code}" copied to clipboard!`, 'success');
            } else {
                showAlert('Failed to copy class code. Please copy manually.', 'danger');
            }
        } catch (err) {
            showAlert('Failed to copy class code. Please copy manually.', 'danger');
        }
        
        document.body.removeChild(textArea);
    });
}

// ===== NOTIF SYSTEM =====
function showAlert(message, type = 'info') {
    const container = document.querySelector('.flash-container') || createFlashContainer();
    
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.innerHTML = `
        ${message}
        <button onclick="this.parentElement.remove()">×</button>
    `;
    
    container.appendChild(alert);
    
    setTimeout(() => {
        if (alert.parentElement) {
            alert.remove();
        }
    }, 3000);
}

function createFlashContainer() {
    const container = document.createElement('div');
    container.className = 'flash-container';
    document.body.appendChild(container);
    return container;
}

function initializeAutoAlerts() {
    setTimeout(() => {
        document.querySelectorAll('.alert').forEach(alert => {
            if (alert.parentElement) {
                alert.style.animation = 'slideOut 0.3s ease';
                setTimeout(() => {
                    if (alert.parentElement) {
                        alert.remove();
                    }
                }, 300);
            }
        });
    }, 5000);
}

// ===== UI FUNCTIONS =====
function toggleSidebar() {
    if (DOM.sidebar && DOM.mainContent) {
        DOM.sidebar.classList.toggle('active');
        DOM.mainContent.classList.toggle('sidebar-active');
    }
}

function toggleDropdown() {
    if (DOM.dropdownMenu) {
        DOM.dropdownMenu.style.display = DOM.dropdownMenu.style.display === 'block' ? 'none' : 'block';
    }
}

function openEditAssignmentModal() {
    const modal = document.getElementById('edit-assignment-modal');
    if (modal) {
        modal.style.display = 'flex';
        document.body.style.overflow = 'hidden';
    }
}

function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.style.display = 'flex';
        document.body.style.overflow = 'hidden';
    }
}

function closeEditModal() {
    const modal = document.getElementById('edit-modal');
    if (modal) {
        modal.style.display = 'none';
        document.body.style.overflow = 'auto';
    }
}


function openEditModal() {
    const modal = document.getElementById('edit-modal');
    if (modal) {
        modal.style.display = 'flex';
        document.body.style.overflow = 'hidden';
    }
}

function openEditModal() {
    const modal = document.getElementById('edit-modal');
    modal.style.display = 'flex';
    modal.classList.add('show');
    document.body.style.overflow = 'hidden';  
}

function closeEditModal() {
    const modal = document.getElementById('edit-modal');
    modal.style.display = 'none';
    modal.classList.remove('show');
    document.body.style.overflow = 'auto'; 
}


document.getElementById('new-assignment-files')?.addEventListener('change', function(e) {
    const preview = document.getElementById('new-files-preview');
    if (this.files.length > 0) {
        let fileList = '<div class="selected-files">Selected files:</div>';
        Array.from(this.files).forEach((file, index) => {
            const fileSize = (file.size / 1024).toFixed(1);
            fileList += `
                <div class="selected-file-item">
                    <span class="file-name">${file.name}</span>
                    <span class="file-size">(${fileSize} KB)</span>
                </div>
            `;
        });
        preview.innerHTML = fileList;
    } else {
        preview.innerHTML = '<div class="no-files">No files selected</div>';
    }
});

document.getElementById('update-files')?.addEventListener('change', function(e) {
 
});

document.getElementById('new-files')?.addEventListener('change', function(e) {

});


document.addEventListener('click', function(event) {
    const modal = document.getElementById('edit-modal');
    if (modal && event.target === modal) {
        closeEditModal();
    }
});


document.addEventListener('keydown', function(event) {
    if (event.key === 'Escape') {
        closeEditModal();
    }
});
function scrollToUpdateForm() {
    const updateForm = document.querySelector('#update-submission-form');
    if (updateForm) {
        updateForm.scrollIntoView({ behavior: 'smooth' });
    }
}

function updateCommentCount(announcementId, count) {
    const commentCountElement = document.getElementById('comment-count-' + announcementId);
    if (commentCountElement) {
        commentCountElement.textContent = count;
    }
}

function deleteComment(commentId, announcementId) {
    if (!confirm('Delete this comment?')) return;
    
    fetch(`/comment/${commentId}/delete`, {
        method: 'POST',
        headers: {
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            const element = document.getElementById('comment-' + commentId);
            if (element) element.remove();
            
            const countElement = document.getElementById('comment-count-' + announcementId);
            if (countElement && data.comment_count !== undefined) {
                countElement.textContent = data.comment_count;
            }
            
            alert('Comment deleted');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error deleting comment');
    });
}

function switchTab(tabName) {
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.style.display = 'none';
    });
    
    document.querySelectorAll('.tab-nav a').forEach(link => {
        link.classList.remove('active');
    });
    
    const selectedTab = document.getElementById(tabName + '-tab');
    if (selectedTab) {
        selectedTab.style.display = 'block';
    }
    
    if (event && event.currentTarget) {
        event.currentTarget.classList.add('active');
    }
}

// ===== FILE FUNCTIONS =====
function initializeFilePreview(inputId, previewId) {
    const fileInput = document.getElementById(inputId);
    const preview = document.getElementById(previewId);
    
    if (fileInput && preview) {
        fileInput.addEventListener('change', function(e) {
            preview.innerHTML = '';
            
            if (this.files.length > 0) {
                const fileList = document.createElement('div');
                fileList.className = 'file-preview-list';
                
                Array.from(this.files).forEach((file) => {
                    const fileItem = createFilePreviewItem(file);
                    fileList.appendChild(fileItem);
                });
                
                preview.appendChild(fileList);
            }
        });
    }
}

function createFilePreviewItem(file) {
    const fileItem = document.createElement('div');
    fileItem.className = 'file-preview-item';
    
    const fileIcon = document.createElement('span');
    fileIcon.className = 'file-preview-icon';
    fileIcon.textContent = getFileIcon(file.name);
    
    const fileInfo = document.createElement('div');
    fileInfo.className = 'file-preview-info';
    fileInfo.innerHTML = `
        <span class="file-preview-name">${file.name}</span>
        <div class="file-preview-details">${(file.size / 1024).toFixed(2)} KB • ${getFileExtension(file.name).toUpperCase()}</div>
    `;
    
    fileItem.appendChild(fileIcon);
    fileItem.appendChild(fileInfo);
    
    return fileItem;
}

function initializeFilePreviews() {
    initializeFilePreview('assignment_files', 'file-preview');
    initializeFilePreview('submission_files', 'submission-file-preview');
}

function toggleComments(announcementId) {
    const commentsSection = document.getElementById('comments-' + announcementId);
    if (!commentsSection) {
        console.error('Comments section not found for ID:', announcementId);
        return;
    }
    
    const isVisible = commentsSection.style.display === 'block';
    commentsSection.style.display = isVisible ? 'none' : 'block';
    
    if (!isVisible && !state.loadedComments.has(announcementId)) {
        loadComments(announcementId);
        state.loadedComments.add(announcementId);
    }
}

function loadComments(announcementId) {
    const commentsList = document.getElementById('comments-list-' + announcementId);
    
    if (!commentsList) {
        console.error('Comments list element not found for ID:', announcementId);
        return;
    }
    
    commentsList.innerHTML = '<div class="loading-comments">Loading comments...</div>';
    
    fetch(`/announcement/${announcementId}/comments`)
        .then(response => {
            if (!response.ok) {
                if (response.status === 401 || response.status === 403) {
                    throw new Error('Please log in to view comments');
                }
                throw new Error(`Failed to load comments (Status: ${response.status})`);
            }
            return response.json();
        })
        .then(comments => {
            commentsList.innerHTML = '';
            
            if (comments.error) {
                commentsList.innerHTML = `<div class="error-loading">Error: ${comments.error}</div>`;
                return;
            }
            
            if (!Array.isArray(comments)) {
                console.error('Comments is not an array:', comments);
                commentsList.innerHTML = '<div class="error-loading">Invalid response format</div>';
                return;
            }
            
            if (comments.length === 0) {
                commentsList.innerHTML = '<div class="no-comments">No comments yet.</div>';
                return;
            }
            
            comments.forEach(comment => {
                const commentElement = createCommentElement(comment);
                commentsList.appendChild(commentElement);
            });
            
            updateCommentCount(announcementId, comments.length);
        })
        .catch(error => {
            console.error('Error loading comments:', error);
            commentsList.innerHTML = `<div class="error-loading">Error: ${error.message}</div>`;
        });
}

function createCommentElement(comment) {
    const commentElement = document.createElement('div');
    commentElement.className = 'comment-item';
    
    const currentUserId = parseInt(document.body.getAttribute('data-user-id') || '0');
    const currentUserRole = document.body.getAttribute('data-user-role') || '';
    const canDelete = comment.user_id === currentUserId || currentUserRole === 'teacher';
    
    let profilePicHTML;
    if (comment.profile_picture) {
        profilePicHTML = `<img src="/static/uploads/profiles/${comment.profile_picture}" 
                              alt="${comment.full_name}" 
                              class="comment-profile-pic">`;
    } else {
        profilePicHTML = `<span class="comment-avatar-fallback">${comment.full_name ? comment.full_name[0].toUpperCase() : 'U'}</span>`;
    }
    
    commentElement.innerHTML = `
        <div class="comment-header">
            <div class="comment-avatar-container">
                ${profilePicHTML}
            </div>
            <div class="comment-user-info">
                <div class="comment-user-header">
                    <strong>${comment.full_name}</strong>
                    <span class="comment-role ${comment.role}">${comment.role}</span>
                </div>
                <span class="comment-time">${formatDate(comment.created_at)}</span>
            </div>
            ${canDelete ? 
                `<form method="POST" action="/comment/${comment.id}/delete" onsubmit="return confirm('Delete this comment?')" class="delete-comment-form">
                    <button type="submit" class="btn-delete-comment">🗑️</button>
                </form>` : ''
            }
        </div>
        <div class="comment-content">${comment.content}</div>
    `;
    
    return commentElement;
}

function initializeCommentForms() {
    document.addEventListener('submit', function(e) {
        if (e.target && e.target.closest('.comment-form')) {
            e.preventDefault();
            
            const form = e.target;
            const textarea = form.querySelector('textarea[name="content"]');
            const content = textarea.value.trim();
            
            if (!content) {
                form.reset();
                return;
            }
            
            const announcementId = form.action.split('/').filter(part => part).pop();
            const formData = new FormData(form);
            
            const submitButton = form.querySelector('button[type="submit"]');
            const originalText = submitButton.textContent;
            submitButton.disabled = true;
            submitButton.textContent = 'Posting...';
            
            fetch(form.action, {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                submitButton.disabled = false;
                submitButton.textContent = originalText;
                updateCommentCount(announcementId, data.comment_count);
                form.reset();
                
                const commentsSection = document.getElementById('comments-' + announcementId);
                if (commentsSection.style.display === 'block') {
                    loadComments(announcementId);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                submitButton.disabled = false;
                submitButton.textContent = originalText;
                showAlert('Comment posted', 'success');
                
                setTimeout(() => {
                    window.location.reload();
                }, 1000);
            });
        }
    });
}

// ===== NOTIFICATION SYSTEM =====
function loadNotificationsSimple() {
    fetch('/notifications')
        .then(response => response.json())
        .then(data => {
            const badge = document.getElementById('notificationBadge');
            if (!badge) return;
            
            if (data.unread_count > 0) {
                badge.textContent = data.unread_count;
                badge.style.display = 'inline-flex';
                badge.style.animation = 'pulse 0.5s';
                setTimeout(() => {
                    badge.style.animation = '';
                }, 500);
            } else {
                badge.style.display = 'none';
            }
        })
        .catch(error => console.error('Error loading notifications:', error));
}

function toggleNotifications() {
    const menu = document.getElementById('notificationsMenu');
    const isVisible = menu.style.display === 'block';
    
    menu.style.display = isVisible ? 'none' : 'block';
    
    if (!isVisible) {
        loadNotifications();
    }
}

function loadNotifications() {
    if (!document.getElementById('notificationBadge')) {
        return;
    }
    
    fetch('/notifications')
        .then(response => response.json())
        .then(data => {
            const badge = document.getElementById('notificationBadge');
            const list = document.getElementById('notificationsList');
            
            if (data.unread_count > 0) {
                badge.textContent = data.unread_count;
                badge.style.display = 'inline';
            } else {
                badge.style.display = 'none';
            }
            
            if (list) {
                if (data.notifications.length === 0) {
                    list.innerHTML = '<div class="dropdown-item">No notifications</div>';
                } else {
                    list.innerHTML = '';
                    data.notifications.forEach(notification => {
                        const notificationElement = createNotificationElement(notification);
                        list.appendChild(notificationElement);
                    });
                }
            }
        })
        .catch(error => {
            console.error('Error loading notifications:', error);
        });
}

function createNotificationElement(notification) {
    const element = document.createElement('div');
    element.className = `dropdown-item ${notification.is_read ? '' : 'unread'}`;
    element.style.cssText = 'border-left: 3px solid transparent; padding: 0.75rem 1rem;';
    
    if (!notification.is_read) {
        element.style.borderLeftColor = 'var(--primary)';
        element.style.background = 'var(--bg)';
    }
    
    element.innerHTML = `
        <div style="font-weight: 600; margin-bottom: 0.25rem;">${notification.title}</div>
        <div style="font-size: 0.85rem; color: var(--text-muted); margin-bottom: 0.25rem;">${notification.message}</div>
        <div style="font-size: 0.75rem; color: var(--text-muted);">${formatDate(notification.created_at)}</div>
    `;
    
    if (notification.related_id && notification.related_type) {
        element.style.cursor = 'pointer';
        element.onclick = function() {
            handleNotificationClick(notification);
        };
    }
    
    return element;
}

function handleNotificationClick(notification) {
    fetch('/notifications/mark-read', { method: 'POST' })
        .then(() => {
            switch (notification.related_type) {
                case 'announcement':
                case 'class':
                    window.location.href = `/class/${notification.related_id}`;
                    break;
                case 'assignment':
                    window.location.href = `/assignment/${notification.related_id}`;
                    break;
                default:
                    console.log('Unknown notification type:', notification.related_type);
            }
        });
}

function markAllAsReadAndClear() {
    fetch('/notifications/clear-all', { method: 'POST' })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            const notificationsList = document.getElementById('notificationsList');
            notificationsList.innerHTML = '<div class="dropdown-item">No notifications</div>';
            
            const badge = document.getElementById('notificationBadge');
            if (badge) {
                badge.style.display = 'none';
                badge.textContent = '0';
            }
            
            const dropdown = document.getElementById('notificationsMenu');
            if (dropdown) {
                dropdown.style.display = 'none';
            }
            
            showAlert('All notifications cleared', 'success');
        }
    })
    .catch(error => {
        console.error('Error clearing notifications:', error);
        showAlert('Error clearing notifications', 'danger');
    });
}

// ===== SEARCH SYSTEM =====
function searchClasses(searchTerm) {
    const term = searchTerm.toLowerCase().trim();
    
    const classCards = document.querySelectorAll('.class-card');
    if (classCards.length > 0) {
        let hasMatches = false;
        
        classCards.forEach(card => {
            const title = card.querySelector('h3').textContent.toLowerCase();
            const section = card.querySelector('p').textContent.toLowerCase();
            const teacher = card.querySelector('.class-teacher').textContent.toLowerCase();
            
            const matches = title.includes(term) || section.includes(term) || teacher.includes(term);
            
            if (matches) {
                card.style.display = 'block';
                hasMatches = true;
            } else {
                card.style.display = 'none';
            }
        });
        
        showNoResultsMessage(hasMatches, term, 'classes');
        return;
    }
    
    const assignments = document.querySelectorAll('.tab-content#classwork-tab .card');
    if (assignments.length > 0) {
        let hasMatches = false;
        let totalAssignments = 0;
        
        assignments.forEach(assignment => {
            if (assignment.classList.contains('empty-state')) return;
            
            totalAssignments++;
            const title = assignment.querySelector('h3').textContent.toLowerCase();
            const description = assignment.querySelector('.card-body p')?.textContent.toLowerCase() || '';
            const meta = assignment.querySelector('.card-meta')?.textContent.toLowerCase() || '';
            
            const matches = title.includes(term) || description.includes(term) || meta.includes(term);
            
            if (term === '' || matches) {
                assignment.style.display = 'block';
                if (term !== '') hasMatches = true;
            } else {
                assignment.style.display = 'none';
            }
        });
        
        if (totalAssignments > 0) {
            showNoResultsMessage(hasMatches || term === '', term, 'assignments', '#classwork-tab');
        }
    }
    
    const announcements = document.querySelectorAll('.tab-content#stream-tab .card');
    if (announcements.length > 0) {
        let hasMatches = false;
        let totalAnnouncements = 0;
        
        announcements.forEach(announcement => {
            if (announcement.classList.contains('empty-state')) return;
            
            totalAnnouncements++;
            const title = announcement.querySelector('h3').textContent.toLowerCase();
            const content = announcement.querySelector('.card-body p')?.textContent.toLowerCase() || '';
            const author = announcement.querySelector('.card-meta span:nth-child(1)').textContent.toLowerCase();
            
            const matches = title.includes(term) || content.includes(term) || author.includes(term);
            
            if (term === '' || matches) {
                announcement.style.display = 'block';
                if (term !== '') hasMatches = true;
            } else {
                announcement.style.display = 'none';
            }
        });
        
        if (totalAnnouncements > 0) {
            showNoResultsMessage(hasMatches || term === '', term, 'announcements', '#stream-tab');
        }
    }
    
    const peopleTab = document.querySelector('.tab-content#people-tab');
    if (peopleTab) {
        const studentCards = peopleTab.querySelectorAll('.people-section:last-child .person-card');
        if (studentCards.length > 0) {
            let hasStudentMatches = false;
            
            studentCards.forEach(card => {
                const name = card.querySelector('h3').textContent.toLowerCase();
                const email = card.querySelector('p').textContent.toLowerCase();
                
                const matches = name.includes(term) || email.includes(term);
                
                if (term === '' || matches) {
                    card.style.display = 'flex';
                    if (term !== '') hasStudentMatches = true;
                } else {
                    card.style.display = 'none';
                }
            });
            
            const studentCountElement = peopleTab.querySelector('.people-section:last-child h2');
            if (studentCountElement && studentCountElement.textContent.includes('(')) {
                const visibleStudents = Array.from(studentCards).filter(card => 
                    card.style.display !== 'none').length;
                studentCountElement.innerHTML = `Students (${visibleStudents})`;
            }
            
            const studentSection = peopleTab.querySelector('.people-section:last-child .people-grid');
            if (studentSection) {
                const existingMessage = studentSection.querySelector('.no-search-results');
                if (existingMessage) existingMessage.remove();
                
                if (term && !hasStudentMatches && studentCards.length > 0) {
                    const message = document.createElement('div');
                    message.className = 'no-search-results';
                    message.innerHTML = `
                        <div class="empty-state" style="margin: 2rem 0; border: none; background: transparent;">
                            <div class="empty-state-icon">👤</div>
                            <h3>No students found</h3>
                            <p>No students match "${term}"</p>
                        </div>
                    `;
                    studentSection.appendChild(message);
                }
            }
        }
        
        const teacherCard = peopleTab.querySelector('.people-section:first-child .person-card');
        if (teacherCard) {
            const name = teacherCard.querySelector('h3').textContent.toLowerCase();
            const email = teacherCard.querySelector('p').textContent.toLowerCase();
            
            const matches = name.includes(term) || email.includes(term);
            
            if (term === '' || matches) {
                teacherCard.style.display = 'flex';
            } else {
                teacherCard.style.display = 'none';
            }
        }
    }
}

function showNoResultsMessage(hasMatches, term, type, containerSelector) {
    if (!containerSelector) {
        if (type === 'classes') containerSelector = '.dashboard-container';
        else if (type === 'assignments') containerSelector = '#classwork-tab';
        else if (type === 'announcements') containerSelector = '#stream-tab';
    }
    
    const container = document.querySelector(containerSelector);
    if (!container) return;
    
    const existingMessages = container.querySelectorAll('.no-search-results');
    existingMessages.forEach(msg => {
        if (msg.closest(containerSelector)) msg.remove();
    });
    
    if (term) {
        const defaultEmptyState = container.querySelector('.empty-state:not(.no-search-results)');
        if (defaultEmptyState) {
            defaultEmptyState.style.display = 'none';
        }
    } else {
        const defaultEmptyState = container.querySelector('.empty-state:not(.no-search-results)');
        if (defaultEmptyState) {
            defaultEmptyState.style.display = 'block';
        }
    }
    
    if (term && !hasMatches) {
        const message = document.createElement('div');
        message.className = 'no-search-results';
        message.innerHTML = `
            <div class="empty-state">
                <h3>No ${type} found</h3>
                <p>No results for "${term}"</p>
            </div>
        `;
        
        const firstElement = container.querySelector('.btn-create-assignment, .btn-post-announcement, .card:first-child');
        if (firstElement) {
            firstElement.insertAdjacentElement('afterend', message);
        } else {
            container.appendChild(message);
        }
    }
}


// Initialize file removal functionality
document.addEventListener('DOMContentLoaded', function() {
    // Add event listeners to all remove buttons
    document.querySelectorAll('.btn-remove').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const fileId = this.getAttribute('data-file-id');
            const fileName = this.closest('.file-row').querySelector('.file-name').textContent;
            
            // Check if there are at least 2 files (can't delete the last one)
            const currentFiles = document.querySelectorAll('.submitted-file-item .file-row').length;
            const fileInput = document.getElementById('update-files');
            const newFilesCount = fileInput ? fileInput.files.length : 0;
            
            if (currentFiles == 1 && newFilesCount === 0) {
                alert('❌ You must have at least one file in your submission. Upload new files first before deleting this one.');
                return;
            }
            
            if (confirm(`Are you sure you want to remove "${fileName}" from your submission?`)) {
                removeSubmissionFile(fileId, fileName);
            }
        });
    });
});

function removeSubmissionFile(fileId, fileName) {
    // Send AJAX request to remove the file
    fetch(`/submission-file/${fileId}/delete`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
        },
        body: JSON.stringify({})
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Find and remove the file row
            const fileRow = document.querySelector(`.btn-remove[data-file-id="${fileId}"]`).closest('.file-row');
            if (fileRow) {
                fileRow.style.animation = 'slideOut 0.3s ease';
                setTimeout(() => {
                    if (fileRow.parentElement) {
                        fileRow.remove();
                        updateSubmissionFileCount();
                    }
                }, 300);
            }
            
            // Add file ID to delete submission files input
            const deleteInput = document.getElementById('delete-submission-files');
            if (deleteInput) {
                const currentIds = deleteInput.value ? deleteInput.value.split(',').filter(id => id) : [];
                if (!currentIds.includes(fileId)) {
                    currentIds.push(fileId);
                    deleteInput.value = currentIds.join(',');
                }
            }
            
            // Show success message
            showAlert('✅ File removed successfully!', 'success');
            
            // Update the submit button state
            updateSubmitButtonState();
        } else {
            alert('❌ Error: ' + data.error);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('❌ Error removing file. Please try again.');
    });
}

function showAlert(message, type) {
    // Create alert element
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.innerHTML = `
        ${message}
        <button onclick="this.parentElement.remove()">×</button>
    `;
    
    // Find a place to show the alert
    const container = document.querySelector('.submission-card');
    if (container) {
        container.insertBefore(alert, container.firstChild);
        
        // Remove after 3 seconds
        setTimeout(() => {
            if (alert.parentElement) {
                alert.remove();
            }
        }, 3000);
    }
}

function updateSubmitButtonState() {
    const currentFiles = document.querySelectorAll('.submitted-file-item .file-row').length;
    const deleteInput = document.getElementById('delete-submission-files');
    const fileInput = document.getElementById('update-files');
    
    const filesToDelete = deleteInput ? deleteInput.value.split(',').filter(id => id).length : 0;
    const newFilesCount = fileInput ? fileInput.files.length : 0;
    
    const remainingFiles = currentFiles - filesToDelete + newFilesCount;
    
    const submitButton = document.querySelector('.update-form .btn-submit');
    if (submitButton) {
        const isValid = remainingFiles > 0;
        submitButton.disabled = !isValid;
        submitButton.style.opacity = isValid ? '1' : '0.6';
        submitButton.style.cursor = isValid ? 'pointer' : 'not-allowed';
        
        if (!isValid) {
            submitButton.title = 'You must have at least one file in your submission';
        } else {
            submitButton.title = '';
        }
    }
}

// Initialize file input change event
const updateFileInput = document.getElementById('update-files');
if (updateFileInput) {
    updateFileInput.addEventListener('change', function() {
        updateSubmitButtonState();
    });
}



function resetAllSearches() {
    document.querySelectorAll('.class-card, .tab-content .card, .person-card').forEach(el => {
        el.style.display = 'block';
        if (el.classList.contains('person-card')) {
            el.style.display = 'flex';
        }
    });
    
    document.querySelectorAll('.no-search-results').forEach(el => el.remove());
    
    const studentCountElement = document.querySelector('.people-section:last-child h2');
    if (studentCountElement) {
        const studentCards = document.querySelectorAll('.people-section:last-child .person-card');
        studentCountElement.innerHTML = `Students (${studentCards.length})`;
    }
    
    document.querySelectorAll('.empty-state:not(.no-search-results)').forEach(el => {
        el.style.display = 'block';
    });
}

function initializeSearch() {
    const searchInput = document.getElementById('globalSearchInput');
    if (searchInput) {
        searchInput.addEventListener('input', function(e) {
            searchClasses(e.target.value);
        });
        
        const clearButton = document.createElement('button');
        clearButton.type = 'button';
        clearButton.innerHTML = '×';
        clearButton.className = 'search-clear-btn';
        clearButton.style.cssText = `
            position: absolute;
            right: 12px;
            top: 50%;
            transform: translateY(-50%);
            background: none;
            border: none;
            font-size: 20px;
            cursor: pointer;
            color: #6b7280;
            display: none;
            width: 24px;
            height: 24px;
            border-radius: 50%;
            align-items: center;
            justify-content: center;
        `;
        
        clearButton.addEventListener('click', function() {
            searchInput.value = '';
            resetAllSearches();
            this.style.display = 'none';
        });
        
        searchInput.parentElement.style.position = 'relative';
        searchInput.parentElement.appendChild(clearButton);
        
        searchInput.addEventListener('input', function() {
            clearButton.style.display = this.value ? 'flex' : 'none';
        });
        
        searchInput.addEventListener('keydown', function(e) {
            if (e.key === 'Escape') {
                this.value = '';
                resetAllSearches();
                clearButton.style.display = 'none';
            }
        });
    }
}

function initializeCopyButtons() {
    console.log("initializeCopyButtons() RUNNING");

    document.addEventListener('click', function(e) {
        if (e.target && e.target.classList.contains('btn-copy-code')) {
            console.log("CLICK DETECTED"); 
        }
    });
}


// ===== SUBMISSION VALIDATION SYSTEM =====
function validateFiles(fileList) {
    if (!fileList || fileList.length === 0) {
        return false;
    }
    
    for (let i = 0; i < fileList.length; i++) {
        const file = fileList[i];
        
        if (file.size > 10 * 1024 * 1024) {
            showAlert(`❌ File "${file.name}" is too large (max 10MB).`, 'danger');
            return false;
        }
        
        const allowedExtensions = ['pdf', 'doc', 'docx', 'txt', 'jpg', 'jpeg', 'png', 'zip', 'rar', 'mp4', 'avi', 'mov', 'mp3', 'wav'];
        const extension = file.name.split('.').pop().toLowerCase();
        
        if (!allowedExtensions.includes(extension)) {
            showAlert(`❌ File type not allowed: "${file.name}". Allowed: ${allowedExtensions.join(', ')}`, 'danger');
            return false;
        }
        
        if (file.size === 0) {
            showAlert(`❌ File "${file.name}" appears to be empty.`, 'danger');
            return false;
        }
    }
    
    return true;
}

function validateUpdateSubmission() {
    const currentFiles = document.querySelectorAll('.submitted-file-item').length;
    const deleteInput = document.getElementById('delete-submission-files');
    const fileInput = document.getElementById('submission_files');
    
    const filesToDelete = deleteInput ? deleteInput.value.split(',').filter(id => id).length : 0;
    const newFiles = fileInput ? fileInput.files.length : 0;
    
    const remainingFiles = currentFiles - filesToDelete + newFiles;
    
    if (remainingFiles <= 0) {
        showAlert('❌ You must have at least one file in your submission.', 'danger');
        return false;
    }
    
    return true;
}

function updateSubmitButtonState() {
    const currentFiles = document.querySelectorAll('.submitted-file-item').length;
    const deleteInput = document.getElementById('delete-submission-files');
    const fileInput = document.getElementById('submission_files');
    
    const filesToDelete = deleteInput ? deleteInput.value.split(',').filter(id => id).length : 0;
    const newFiles = fileInput ? fileInput.files.length : 0;
    
    const remainingFiles = currentFiles - filesToDelete + newFiles;
    
    const submitButton = document.querySelector('#update-submit-btn');
    if (submitButton) {
        const isValid = remainingFiles > 0;
        submitButton.disabled = !isValid;
        submitButton.style.opacity = isValid ? '1' : '0.6';
        submitButton.style.cursor = isValid ? 'pointer' : 'not-allowed';
        
        if (!isValid) {
            submitButton.title = 'You must have at least one file in your submission';
        } else {
            submitButton.title = '';
        }
    }
}

function deleteSubmissionFile(fileId, fileName) {
    fetch(`/submission-file/${fileId}/delete`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            const fileItem = document.querySelector(`.submitted-file-item[data-file-id="${fileId}"]`);
            if (fileItem) {
                fileItem.style.animation = 'slideOut 0.3s ease';
                setTimeout(() => {
                    if (fileItem.parentElement) {
                        fileItem.remove();
                        updateSubmitButtonState();
                    }
                }, 300);
            }
            
            const deleteInput = document.getElementById('delete-submission-files');
            if (deleteInput) {
                const currentIds = deleteInput.value ? deleteInput.value.split(',').filter(id => id) : [];
                if (!currentIds.includes(fileId)) {
                    currentIds.push(fileId);
                    deleteInput.value = currentIds.join(',');
                }
            }
            
            showAlert('✅ File deleted successfully!', 'success');
        } else {
            showAlert('❌ Error: ' + data.error, 'danger');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showAlert('❌ Error deleting file', 'danger');
    });
}

function handleFileDeletion(e) {
    const button = e.currentTarget || e.target;
    const fileId = button.getAttribute('data-file-id');
    const fileName = button.getAttribute('data-file-name');
    
    const currentFileCount = document.querySelectorAll('.submitted-file-item').length;
    const fileInput = document.getElementById('submission_files');
    const newFilesCount = fileInput ? fileInput.files.length : 0;
    
    if (currentFileCount <= 1 && newFilesCount === 0) {
        showAlert('❌ You must have at least one file in your submission. Upload new files first before deleting this one.', 'danger');
        return;
    }
    
    if (confirm(`Are you sure you want to delete "${fileName}"?`)) {
        deleteSubmissionFile(fileId, fileName);
    }
}

function initializeSubmissionValidation() {
    const newForm = document.getElementById('new-submission-form');
    if (newForm) {
        const newFileInput = newForm.querySelector('#submission_files');
        const newSubmitBtn = newForm.querySelector('#submit-btn');
        
        if (newFileInput && newSubmitBtn) {
            newFileInput.addEventListener('change', function() {
                const hasFiles = this.files.length > 0;
                newSubmitBtn.disabled = !hasFiles;
                newSubmitBtn.style.opacity = hasFiles ? '1' : '0.6';
                newSubmitBtn.style.cursor = hasFiles ? 'pointer' : 'not-allowed';
                
                if (!hasFiles) {
                    newSubmitBtn.title = 'Please upload at least one file';
                } else {
                    newSubmitBtn.title = '';
                }
            });
            
            newSubmitBtn.disabled = newFileInput.files.length === 0;
            newSubmitBtn.style.opacity = newFileInput.files.length === 0 ? '0.6' : '1';
            newSubmitBtn.style.cursor = newFileInput.files.length === 0 ? 'not-allowed' : 'pointer';
            
            newForm.addEventListener('submit', function(e) {
                if (newFileInput.files.length === 0) {
                    e.preventDefault();
                    showAlert('❌ Please upload at least one file to submit.', 'danger');
                    newFileInput.focus();
                    return false;
                }
                return true;
            });
        }
    }
    
    const updateForm = document.getElementById('update-submission-form');
    if (updateForm) {
        const updateFileInput = updateForm.querySelector('#submission_files');
        const updateSubmitBtn = updateForm.querySelector('#update-submit-btn');
        const deleteInput = updateForm.querySelector('#delete-submission-files');
        
        if (updateFileInput && updateSubmitBtn && deleteInput) {
            document.querySelectorAll('.delete-submission-file').forEach(button => {
                button.addEventListener('click', handleFileDeletion);
            });
            
            updateFileInput.addEventListener('change', updateSubmitButtonState);
            updateSubmitButtonState();
            
            updateForm.addEventListener('submit', function(e) {
                if (!validateUpdateSubmission()) {
                    e.preventDefault();
                    return false;
                }
                return true;
            });
        }
    }
}

function showNoFilesWarning() {
    const warningDiv = document.createElement('div');
    warningDiv.className = 'no-files-warning-modal';
    warningDiv.innerHTML = `
        <div class="warning-content">
            <div class="warning-icon">⚠️</div>
            <h3>No Files Uploaded</h3>
            <p>You haven't uploaded any files for this assignment.</p>
            <p class="warning-subtext">Are you sure you want to submit without any files?</p>
            <div class="warning-buttons">
                <button class="btn btn-secondary" id="cancel-submit">Cancel</button>
                <button class="btn btn-danger" id="submit-anyway">Submit Anyway</button>
            </div>
        </div>
    `;
    
    document.body.appendChild(warningDiv);
    
    document.getElementById('cancel-submit').addEventListener('click', function() {
        warningDiv.remove();
    });
    
    document.getElementById('submit-anyway').addEventListener('click', function() {
        const newForm = document.getElementById('new-submission-form');
        const updateForm = document.getElementById('update-submission-form');
        
        if (newForm) {
            warningDiv.remove();
            newForm.submit();
        } else if (updateForm) {
            warningDiv.remove();
            updateForm.submit();
        }
    });
    
    warningDiv.addEventListener('click', function(e) {
        if (e.target === warningDiv) {
            warningDiv.remove();
        }
    });
    
    const handleEscape = function(e) {
        if (e.key === 'Escape') {
            warningDiv.remove();
            document.removeEventListener('keydown', handleEscape);
        }
    };
    document.addEventListener('keydown', handleEscape);
}

function initializeSubmissionConfirmation() {
    const newForm = document.getElementById('new-submission-form');
    if (newForm) {
        newForm.addEventListener('submit', function(e) {
            const fileInput = this.querySelector('#submission_files');
            if (fileInput && fileInput.files.length === 0) {
                e.preventDefault();
                showNoFilesWarning();
                return false;
            }
            
            if (!validateFiles(fileInput.files)) {
                e.preventDefault();
                return false;
            }
            
            if (!confirm('📤 Are you sure you want to submit this assignment?')) {
                e.preventDefault();
                return false;
            }
            
            return true;
        });
    }
    
    const updateForm = document.getElementById('update-submission-form');
    if (updateForm) {
        updateForm.addEventListener('submit', function(e) {
            if (!validateUpdateSubmission()) {
                e.preventDefault();
                return false;
            }
            
            const fileInput = this.querySelector('#submission_files');
            const deleteInput = this.querySelector('#delete-submission-files');
            const currentFiles = document.querySelectorAll('.submitted-file-item').length;
            
            const filesToDelete = deleteInput ? deleteInput.value.split(',').filter(id => id).length : 0;
            const newFilesCount = fileInput ? fileInput.files.length : 0;
            
            if (newFilesCount === 0 && filesToDelete === 0) {
                if (!confirm('📝 You\'re only updating your comments. Are you sure you want to update?')) {
                    e.preventDefault();
                    return false;
                }
            } else {
                let message = '🔄 Are you sure you want to update your submission?';
                if (filesToDelete > 0) {
                    message += `\n⚠️ ${filesToDelete} file(s) will be deleted.`;
                }
                if (newFilesCount > 0) {
                    message += `\n📁 ${newFilesCount} new file(s) will be added.`;
                }
                
                if (!confirm(message)) {
                    e.preventDefault();
                    return false;
                }
            }
            
            return true;
        });
    }
}

// Function to toggle card expansion
function toggleCardExpand(card) {
    // First, close any other expanded cards
    document.querySelectorAll('.person-card.expanded').forEach(expandedCard => {
        if (expandedCard !== card) {
            expandedCard.classList.remove('expanded');
        }
    });
    
    // Toggle current card
    card.classList.toggle('expanded');
    
    // If we're expanding, scroll the card into view nicely
    if (card.classList.contains('expanded')) {
        card.scrollIntoView({
            behavior: 'smooth',
            block: 'center'
        });
    }
}

// Initialize card click handlers
document.addEventListener('DOMContentLoaded', function() {
    // Add click handlers to all person cards
    document.querySelectorAll('.person-card').forEach(card => {
        card.addEventListener('click', function(e) {
            // Don't trigger if clicking on a link or button inside
            if (e.target.tagName === 'A' || e.target.tagName === 'BUTTON') {
                return;
            }
            toggleCardExpand(this);
        });
    });
    
    // Close expanded cards when clicking outside
    document.addEventListener('click', function(e) {
        if (!e.target.closest('.person-card')) {
            document.querySelectorAll('.person-card.expanded').forEach(card => {
                card.classList.remove('expanded');
            });
        }
    });
});

// Also close with Escape key
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        document.querySelectorAll('.person-card.expanded').forEach(card => {
            card.classList.remove('expanded');
        });
    }
});

// ===== FILE UPLOAD FEEDBACK =====
function initializeFileUploadFeedback() {
    const fileInputs = document.querySelectorAll('input[type="file"][name="submission_files"]');
    
    fileInputs.forEach(input => {
        input.addEventListener('change', function() {
            const files = this.files;
            
            if (files.length > 0) {
                const fileCount = files.length;
                let fileSize = 0;
                
                for (let i = 0; i < files.length; i++) {
                    fileSize += files[i].size;
                }
                
                const fileSizeMB = (fileSize / (1024 * 1024)).toFixed(2);
                
                let feedback = this.parentElement.querySelector('.file-upload-feedback');
                if (!feedback) {
                    feedback = document.createElement('div');
                    feedback.className = 'file-upload-feedback alert alert-info';
                    this.parentElement.appendChild(feedback);
                }
                
                feedback.innerHTML = `
                    <strong>${fileCount}  selected</strong><br>
                     Total size: ${fileSizeMB} MB
                    ${fileSize > 5 * 1024 * 1024 ? '<br>⚠️ Large files may take longer to upload' : ''}
                `;
                
            } else {
                const feedback = this.parentElement.querySelector('.file-upload-feedback');
                if (feedback) {
                    feedback.remove();
                }
            }
        });
    });
}

// ===== INITIALIZATION FUNCTIONS =====
function initializeDateFormats() {
    document.querySelectorAll('[data-date]').forEach(element => {
        const date = element.getAttribute('data-date');
        element.textContent = formatDate(date);
    });
    
    document.querySelectorAll('[data-datetime]').forEach(element => {
        const date = element.getAttribute('data-datetime');
        element.textContent = formatDateTime(date);
    });
}

function initializeClassView() {
    document.querySelectorAll('.tab-content').forEach(tab => {
        if (tab.id !== 'stream-tab') {
            tab.style.display = 'none';
        }
    });
}

function initializeSlideoutAnimation() {
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slideOut {
            from { transform: translateX(0); opacity: 1; }
            to { transform: translateX(100%); opacity: 0; }
        }
        
        .sidebar {
            transform: translateX(-100%);
            transition: transform 0.3s ease;
        }
        
        .sidebar.active {
            transform: translateX(0);
        }
        
        .main-content.sidebar-active {
            margin-left: 250px;
        }
    `;
    document.head.appendChild(style);
}

function setupEventListeners() {
    document.addEventListener('click', (e) => {
        if (e.target.classList.contains('modal-overlay')) {
            e.target.style.display = 'none';
            document.body.style.overflow = '';
        }
    });
    
    document.addEventListener('click', (e) => {
        if (DOM.dropdownMenu && DOM.userAvatar && 
            !DOM.dropdownMenu.contains(e.target) && 
            !DOM.userAvatar.contains(e.target)) {
            DOM.dropdownMenu.style.display = 'none';
        }
    });
    
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            document.querySelectorAll('.modal-overlay[style*="display: flex"]').forEach(modal => {
                modal.style.display = 'none';
                document.body.style.overflow = '';
            });
        }
    });
}

function validateGradeForm(form) {
    const gradeInput = form.querySelector('input[name="grade"]');
    const grade = parseFloat(gradeInput.value);
    
    if (isNaN(grade)) {
        alert('Please enter a valid grade');
        gradeInput.focus();
        return false;
    }
    
    if (grade < 0) {
        alert('Grade cannot be negative');
        gradeInput.focus();
        return false;
    }
    
    const maxGrade = parseFloat(gradeInput.getAttribute('max'));
    if (maxGrade && grade > maxGrade) {
        alert(`Grade cannot exceed ${maxGrade}`);
        gradeInput.focus();
        return false;
    }
    
    if (!confirm('Submit this grade? Once submitted, it cannot be changed.')) {
        return false;
    }
    
    return true;
}

function openEditAssignmentModal() {
    const modal = document.getElementById('edit-assignment-modal');
    if (modal) {
        modal.style.display = 'flex';
        document.body.style.overflow = 'hidden';
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.style.display = 'none';
        document.body.style.overflow = 'auto';
    }
}

document.addEventListener('click', function (e) {
    const notifMenu = document.getElementById('notificationsMenu');
    const notifBell = document.getElementById('notificationBell'); 

    if (!notifMenu) return;

   
    if (!notifMenu.contains(e.target) && !notifBell.contains(e.target)) {
        notifMenu.style.display = 'none';
    }
});



function initializeFileDeletion() {
    document.querySelectorAll('.delete-file-btn').forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const fileId = this.dataset.fileId;
            const fileName = this.dataset.fileName;
            
            if (confirm(`Delete "${fileName}" from your submission?`)) {
                fetch(`/submission-file/${fileId}/delete`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-Requested-With': 'XMLHttpRequest'
                    }
                })
                .then(res => res.json())
                .then(data => {
                    if (data.success) {
                        const fileCard = document.querySelector(`.submission-file-card[data-file-id="${fileId}"]`);
                        if (fileCard) {
                            fileCard.style.opacity = '0';
                            fileCard.style.transform = 'translateX(-20px)';
                            setTimeout(() => fileCard.remove(), 300);
                        }
                        
                        const deleteInput = document.getElementById('delete-submission-files');
                        if (deleteInput) {
                            const ids = deleteInput.value ? deleteInput.value.split(',') : [];
                            if (!ids.includes(fileId)) {
                                ids.push(fileId);
                                deleteInput.value = ids.join(',');
                            }
                        }
                        
                        showNotification('File removed successfully', 'success');
                    }
                })
                .catch(err => {
                    console.error('Delete error:', err);
                    showNotification('Error deleting file', 'danger');
                });
            }
        });
    });
}


function initializeFileUploadPreview() {
    document.querySelectorAll('input[type="file"]').forEach(input => {
        input.addEventListener('change', function() {
            const label = this.closest('.file-upload-label');
            if (label && this.files.length > 0) {
                const count = this.files.length;
                const size = Array.from(this.files).reduce((acc, file) => acc + file.size, 0);
                const sizeMB = (size / (1024 * 1024)).toFixed(2);
                
                const hintElement = label.querySelector('.upload-hint');
                if (hintElement) {
                    hintElement.textContent = 
                        `${count} file${count > 1 ? 's' : ''} selected • ${sizeMB} MB`;
                }
            }
        });
    });
}


function initializeFormSubmissionHandlers() {
    const newForm = document.getElementById('new-submission-form');
    const updateForm = document.getElementById('update-submission-form');
    
    if (newForm) {
        newForm.addEventListener('submit', function(e) {
            const fileInput = this.querySelector('input[type="file"]');
            if (fileInput.files.length === 0) {
                e.preventDefault();
                showNotification('Please select at least one file to submit', 'danger');
                fileInput.focus();
                return false;
            }
            if (!confirm('Submit this assignment? You can update it later if needed.')) {
                e.preventDefault();
                return false;
            }
        });
    }
    
    if (updateForm) {
        updateForm.addEventListener('submit', function(e) {
            const fileInput = this.querySelector('input[type="file"]');
            const remainingFiles = document.querySelectorAll('.submission-file-card').length;
            
            if (remainingFiles === 0 && fileInput.files.length === 0) {
                e.preventDefault();
                showNotification('You must have at least one file in your submission', 'danger');
                return false;
            }
            if (!confirm('Update your submission?')) {
                e.preventDefault();
                return false;
            }
        });
    }
}


function showNotification(message, type) {
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.innerHTML = `
        ${message}
        <button onclick="this.parentElement.remove()">×</button>
    `;
    const container = document.querySelector('.dashboard-container');
    if (container) {
        container.prepend(alert);
        setTimeout(() => alert.remove(), 3000);
    }
}


function initializeModalClickOutside() {
    document.addEventListener('DOMContentLoaded', function() {
        const modals = document.querySelectorAll('.modal-overlay');
        modals.forEach(modal => {
            modal.addEventListener('click', function(e) {
                if (e.target === this) {
                    closeModal(this.id);
                }
            });
        });
    });
}



// ===== MAIN =====
document.addEventListener('DOMContentLoaded', function() {
    initializeDateFormats();
    initializeAutoAlerts();
    initializeFilePreviews();
    initializeClassView();
    initializeSlideoutAnimation();
    initializeCommentForms();
    initializeSubmissionValidation();
    initializeSubmissionConfirmation();
    initializeFileUploadFeedback();
    initializeCopyButtons();
    updateSubmitButtonState();
updateSubmissionFileCount();
        initializeFileDeletion();
            initializeFileUploadPreview();
                initializeFormSubmissionHandlers();
        initializeModalClickOutside();

    initializeSearch();
    setupEventListeners();
    
    loadNotificationsSimple();
    setInterval(loadNotificationsSimple, 30000);
    
    document.addEventListener('visibilitychange', function() {
        if (!document.hidden) {
            loadNotificationsSimple();
        }
    });
    console.log("Copy listener added");
    console.log('ClassHub JavaScript initialized successfully!');
});
